"""Exact production package smoke check through the native Media/Radio entry.

Run only against the disclosed isolated HMI emulator. No rehearsal plugin,
added focus events, direct callbacks, preference seeding or host-drawn menus.
"""
import argparse,hashlib,html,json,re,subprocess,sys,time,urllib.request
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--run',default='production-a');p.add_argument('--v23',action='store_true');a=p.parse_args()
root=a.directory.resolve();run=root/'cache/runs'/a.run
def serial():return (run/'serial.log').read_bytes().decode(errors='replace') if (run/'serial.log').exists() else ''
def wait(text,timeout=600):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if text in serial():return
        time.sleep(.25)
    raise TimeoutError(text)
def key(action,delay=3):subprocess.run([sys.executable,str(root/'input.py'),a.run,action],check=True);time.sleep(delay)
def scene():
    b=urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=30).read()
    return b,{k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',b.decode())}
def shot(label):
    label='final-'+label
    subprocess.run([sys.executable,str(root/'capture.py'),a.run,label],check=True)
    b,v=scene();(run/(label+'.native.html')).write_bytes(b);return v
wait('IDRIVE_HMI_CONTROLLER_READY');key('menu',15);wait('SUPRA_NATIVE_INPUT_FOCUS_READY',120)
key('radio',10)
# Controller registration precedes completion of the native page registry.
# Wait for the actual registered Media entry, not a fixed startup sleep.
end=time.monotonic()+180
while time.monotonic()<end:
    b,v=scene()
    if v.get('10003.4.Text','').startswith('$handle:'):break
    key('radio',5)
else:raise TimeoutError('Native Media/Radio entry not instantiated')
for unused in range(10):
    if scene()[1].get('10003.eParam_FocusRow')=='0':break
    key('ccw')
else:raise AssertionError('Cannot focus first Media row through controller')
shot('01-media')
key('cw');key('cw');key('cw');shot('02-factory-entry')
key('select',10);shot('03-main')
if a.v23:
    for _ in range(4):key('cw')
    key('select',8);shot('04-layouts-default')
    key('cw');key('select');v=shot('05-converge');assert v['110006.0.Text']=='Dashboard style: Converge'
    key('cw');key('select');v=shot('06-orbit');assert v['110006.0.Text']=='Dashboard style: Orbit'
    key('back');key('cw');key('select',8);shot('07-colors-default')
    for _ in range(5):key('cw')
    key('select');v=shot('08-violet');assert v['110007.0.Text']=='Tach color: Violet'
    key('back');key('back');shot('09-return-media')
    key('select',8);v=shot('10-reopened');assert v['110006.0.Text']=='Dashboard style: Orbit' and v['110007.0.Text']=='Tach color: Violet'
else:
    key('cw');key('cw');key('cw');key('select',8)
    v=shot('04-rpm-default');assert v['110007.0.Text']=='6500 RPM' and v['110008.0.Value']=='55',v.get('110007.0.Text')
    key('select');key('cw');key('cw');v=shot('05-rpm-saved');assert v['110007.0.Text']=='6700 RPM' and v['110008.0.Value']=='57'
    key('back');shot('06-back-main');key('select',8);v=shot('07-rpm-reopened');assert v['110007.0.Text']=='6700 RPM' and v['110008.0.Value']=='57'
    key('back');key('back');shot('08-return-media')
s=serial();assert 'SUPRA_NATIVE_CALLBACK' not in s and 'SUPRA_NATIVE_REHEARSAL' not in s
identity=json.loads((root/'package-identity.json').read_text())
assert identity['libSupraV22Settings.so']==('3d9dcce5e60ddcfe0054d5261b3a0ac806d4d1ef782b3fda184d2707579855a3' if a.v23 else 'f3bc8195f1c62855fcb3608be58975d8639e4bf69b612fd89ab5896bbfce2512')
report=dict(passed=True,production_package=identity,native_factory_entry=True,rotary_save_and_reopen=True,layouts_and_color=a.v23,
            added_rehearsal_events=False,direct_callbacks=False,physical_head_unit=False,
            scope='Exact five-file production package inside the previously disclosed HMI graphics/input/platform emulator accommodations. No instrumented menu or added XML focus events.',
            screenshots={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in run.glob('final-*.png')})
(root/'production-verification.json').write_text(json.dumps(report,indent=2)+'\n');print('PRODUCTION_MENU_PASSED',flush=True)
