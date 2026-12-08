"""Exercise warning colors through actual isolated native HMI controller input.

Requires the existing disclosed HMI emulator platform accommodations. No direct
plugin calls, preference seeding, vehicle access or deployment.
"""
import argparse
import hashlib
import html
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from generate_v21_metric_menu import COLORS, WARNINGS

def run(root, name):
    root=root.resolve();out=root/'cache/runs'/name;steps=[]
    if (out/'warnings-01-main.png').exists() or (root/'verification.json').exists():
        raise FileExistsError('Use a fresh isolated run')
    def serial():
        p=out/'serial.log';return p.read_text(errors='replace') if p.exists() else ''
    def key(action, delay=1.2):
        subprocess.run([sys.executable,str(root/'input.py'),name,action],check=True,stdout=subprocess.DEVNULL)
        time.sleep(delay);steps.append(dict(action=action,at_ns=time.monotonic_ns()))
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
    key('menu',10);key('radio',8);end=time.monotonic()+180
    while not scene()[1].get('10003.4.Text','').startswith('$handle:'):
        if time.monotonic()>end:raise TimeoutError('native factory Media entry')
        key('radio',3)
    for _ in range(12):
        if scene()[1].get('10003.eParam_FocusRow')=='0':break
        key('ccw')
    else:raise AssertionError('Media focus')
    for _ in range(3):key('cw')
    key('select',4);shot('warnings-01-main')
    for _ in range(7):key('cw')
    shot('warnings-02-entry');key('select',4);values=shot('warnings-03-defaults')
    for name_,color in zip(WARNINGS,['Amber','Orange','Red']):assert name_+': '+color in values.values()
    for band,name_ in enumerate(WARNINGS):
        if band:key('cw')
        key('select',3)
        for color,label in enumerate(COLORS):
            if color:key('cw')
            key('select');values=scene()[1]
            assert name_+': '+label in values.values(),(band,color,values)
            steps.append(dict(accepted_band=band,accepted_color=color,label=label))
        shot(f'warnings-04-band-{band}-ice-blue');key('back')
    values=shot('warnings-05-saved')
    for name_ in WARNINGS:assert name_+': Ice Blue' in values.values()
    key('back');key('select',3);values=shot('warnings-06-reopened')
    for name_ in WARNINGS:assert name_+': Ice Blue' in values.values()
    assert 'SUPRA_NATIVE_CALLBACK' not in serial() and 'SUPRA_NATIVE_REHEARSAL' not in serial()
    result=dict(passed=True,scope='Actual QNX HMI/plugin and controller bridge with retained graphics/platform accommodations',
                selections=39,reopen_persistence=True,process_restart_tested=False,physical_car=False,
                identity=json.loads((root/'package-identity.json').read_text()),steps=steps,
                screenshots={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('warnings-*.png')})
    (root/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print('NATIVE_WARNING_MENU_PASSED')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--run',default='warnings-a');a=p.parse_args();run(a.directory,a.run)
