"""Offline native My Vehicle minimal-mode menu check using the existing isolated HMI controls.

No vehicle connection, preference seeding or direct settings callbacks.
The caller prepares/starts the disposable production-package HMI. This test
stops that named emulator through its recorded QMP channel on completion.
"""
import argparse,hashlib,html,json,re,subprocess,sys,time,urllib.request,urllib.error
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--run',default='my-vehicle-final');p.add_argument('--parent-ready',action='store_true',help='Resume from a captured native My Vehicle parent after ordinary inputs');a=p.parse_args()
 root=a.directory.resolve();run=root/'cache/runs'/a.run
 report={'passed':False,'direct_callbacks':False,'physical_head_unit':False}
 def serial():return (run/'serial.log').read_text(errors='replace') if (run/'serial.log').exists() else ''
 def wait(fn,seconds):
  end=time.monotonic()+seconds
  while time.monotonic()<end:
   try:
    if fn():return
   except (TimeoutError,urllib.error.URLError,ConnectionError):pass
   time.sleep(.25)
  raise TimeoutError('Native menu condition not observed')
 def key(action,delay=1.5):
  subprocess.run([sys.executable,str(root/'input.py'),a.run,action],check=True);time.sleep(delay)
 def scene():
  b=urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=15).read()
  return b,{k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',b.decode())}
 def shot(name):
  subprocess.run([sys.executable,str(root/'capture.py'),a.run,name],check=True)
  b,v=scene();(run/(name+'.native.html')).write_bytes(b);return v
 try:
  identity=json.loads((root/'package-identity.json').read_text())
  package=root/'rootfs/opt/hmi/ID5/data/ro/Plugins/SupraV22Settings'
  assert len(identity)==5
  for n,h in identity.items():assert hashlib.sha256((package/n).read_bytes()).hexdigest()==h
  if not a.parent_ready:
   wait(lambda:'IDRIVE_HMI_CONTROLLER_READY' in serial(),600);key('menu',10)
   wait(lambda:'SUPRA_NATIVE_INPUT_FOCUS_READY' in serial(),120)
   # Native focus registration precedes this fixture's initial Home rendering.
   # Allow initial rendering to settle before sending navigation input.
   time.sleep(60);key('menu',15);shot('my-vehicle-home-ready')
   key('select',8);key('cw',5);key('cw',5);key('select',8)
  # The factory row uses a native localized-text handle, not a literal.
  # Verify its registered slot, capture it, then prove its actual consumer by entry.
  v=shot('my-vehicle-parent-ready')
  assert v.get('42069.5.Text','').startswith('$handle:'), 'Native My Vehicle registration absent'
  for _ in range(5):key('cw')
  v=shot('my-vehicle-highlight')
  assert v.get('42069.eParam_FocusRow')=='5', 'Performance HUD row not focused'
  key('select',5);shot('minimal-main-before')
  for _ in range(4):key('cw')
  key('select',4);shot('minimal-layouts-original')
  for _ in range(4):key('cw')
  labels=['Shift cue','Shift cue + Ramp','Speed only (MPH)','Speed alert (MPH)']
  for i,label in enumerate(labels):
   if i:key('cw')
   key('select',2);v=shot('minimal-production-style-'+str(i+5));assert 'Dashboard style: '+label in v.values(),label
  key('back')
  for _ in range(4):key('cw')
  key('select',4);shot('minimal-production-settings')
  key('select',3);key('select');key('ccw');key('ccw');key('ccw');v=shot('minimal-production-brightness');assert 'Brightness: 85%' in v.values()
  key('select');key('back')
  for _ in range(4):key('cw')
  key('select',3);key('select');key('cw');key('cw');v=shot('minimal-production-speed-threshold');assert 'Speed alert: 72 MPH' in v.values()
  key('select');key('back');key('back');key('back');v=shot('minimal-production-factory-return');assert v.get('42069.5.Text','').startswith('$handle:') and v.get('42069.eParam_FocusRow')=='5';key('select',4)
  v=shot('minimal-production-reopened');assert 'Dashboard style: Speed alert (MPH)' in v.values()
  for _ in range(8):key('cw')
  key('select',4);v=shot('minimal-production-settings-retained')
  assert 'Brightness: 85%' in v.values() and 'Speed alert: 72 MPH' in v.values()
  assert 'SUPRA_NATIVE_CALLBACK' not in serial() and 'SUPRA_NATIVE_REHEARSAL' not in serial()
  report.update(passed=True,identity=identity,native_menu_selection=True,back_and_reopen_retained=True,entry='My Vehicle',
   screenshots={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in run.glob('*.png')},
   scope='Exact production My Vehicle menu in the existing native HMI graphics/input/platform emulator; ordinary Home/knob input recorded in order. No added menu observer or direct callbacks. Unchanged library and worker retain the prior combined native/receiver restart proof.')
 finally:
  try:
   if report['passed']:
    subprocess.run([sys.executable,str(root/'quit.py'),a.run],check=True,timeout=15);report['qmp_quit_accepted']=True
   else:report['emulator_left_for_inspection']=True
  finally:(root/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report))

if __name__=='__main__':main()
