"""Uninstrumented public2.1 menu in the retained isolated native HMI emulator.

Uses the existing controller bridge, native widget handling and read-only scene
observer. No direct plugin action calls or preference writes. Not a car runner.
"""
import argparse,hashlib,html,json,re,subprocess,sys,time,urllib.request
from pathlib import Path
from generate_v21_metric_menu import METRICS,COLORS

def run(root,name):
    root=root.resolve();out=root/'cache/runs'/name;steps=[]
    if (out/'01-main.png').exists() or (root/'verification.json').exists():raise FileExistsError('Use a fresh isolated native menu run')
    def serial():return (out/'serial.log').read_bytes().decode(errors='replace') if (out/'serial.log').exists() else ''
    def key(action,delay=1.2):
        subprocess.run([sys.executable,str(root/'input.py'),name,action],check=True,stdout=subprocess.DEVNULL);time.sleep(delay);steps.append(dict(action=action,at_ns=time.monotonic_ns()))
    def scene():
        data=urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=15).read()
        return data,{k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',data.decode())}
    def shot(label):
        subprocess.run([sys.executable,str(root/'capture.py'),name,label],check=True,stdout=subprocess.DEVNULL)
        data,values=scene();(out/(label+'.native.html')).write_bytes(data);return values
    end=time.monotonic()+600
    while 'IDRIVE_HMI_CONTROLLER_READY' not in serial():
        if time.monotonic()>end:raise TimeoutError('native controller initialization')
        time.sleep(.5)
    key('menu',10);key('radio',8)
    end=time.monotonic()+180
    while scene()[1].get('10003.4.Text','').startswith('$handle:') is False:
        if time.monotonic()>end:raise TimeoutError('native factory Media entry')
        key('radio',3)
    for _ in range(12):
        if scene()[1].get('10003.eParam_FocusRow')=='0':break
        key('ccw')
    else:raise AssertionError('Media focus')
    for _ in range(3):key('cw')
    key('select',5);shot('01-main')
    for _ in range(6):key('cw')
    key('select',4);shot('02-fields');key('select',4);shot('03-metric-list')
    for i,label in enumerate(METRICS):
        if i:key('cw')
        key('select')
        values=scene()[1]
        assert 'Left: '+label in values.values(),(i,label,values)
        steps.append(dict(accepted_metric=i,label=label))
        if i in (5,9):shot(f'04-metric-{i}')
    key('back');shot('05-fields-saved');key('back');key('ccw');key('select',4)
    for _ in range(12):key('cw')
    key('select');values=shot('06-ice-blue');assert 'Tach color: Ice Blue' in values.values(),values
    key('back');key('back');key('select',4);values=shot('07-reopened')
    assert 'Tach color: Ice Blue' in values.values()
    key('cw');key('select',4);values=shot('08-fields-reopened');assert 'Left: '+METRICS[9] in values.values()
    assert 'SUPRA_NATIVE_CALLBACK' not in serial() and 'SUPRA_NATIVE_REHEARSAL' not in serial()
    result=dict(passed=True,scope='Actual QNX HMI/plugin and controller bridge; normal factory Media entry; no direct settings calls; emulator graphics/platform accommodations retained',
        metrics=METRICS,extra_color=COLORS[-1],reopen_persistence=True,process_restart_tested=False,physical_car=False,
        identity=json.loads((root/'package-identity.json').read_text()),steps=steps,
        screenshots={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('0*.png')})
    (root/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print('NATIVE_METRIC_MENU_PASSED')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--run',default='metrics-a');a=p.parse_args();run(a.directory,a.run)
