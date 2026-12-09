"""Offline native Ramp menu check using the existing isolated HMI controls.

No vehicle connection, preference seeding or direct settings callbacks.
The caller prepares/starts the disposable production-package HMI. This test
stops that named emulator through its recorded QMP channel on completion.
"""
import argparse,hashlib,html,json,re,subprocess,sys,time,urllib.request,urllib.error
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--run',default='ramp-a');a=p.parse_args()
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
  wait(lambda:'IDRIVE_HMI_CONTROLLER_READY' in serial(),600);key('menu',10)
  wait(lambda:'SUPRA_NATIVE_INPUT_FOCUS_READY' in serial(),120);key('radio',8)
  def media_ready():
   if scene()[1].get('10003.4.Text','').startswith('$handle:'):return True
   key('radio',3);return False
  wait(media_ready,180)
  for _ in range(12):
   if scene()[1].get('10003.eParam_FocusRow')=='0':break
   key('ccw')
  else:raise RuntimeError('Registered Media entry not focused')
  for _ in range(3):key('cw')
  key('select',5);shot('ramp-main-before')
  for _ in range(4):key('cw')
  key('select',4);shot('ramp-layout-options')
  for _ in range(3):key('cw')
  key('select',3);v=shot('ramp-selected');assert 'Dashboard style: Ramp' in v.values()
  key('back');key('back');shot('ramp-factory-return');key('select',4)
  v=shot('ramp-main-reopened');assert 'Dashboard style: Ramp' in v.values()
  assert 'SUPRA_NATIVE_CALLBACK' not in serial() and 'SUPRA_NATIVE_REHEARSAL' not in serial()
  report.update(passed=True,identity=identity,native_menu_selection=True,back_and_reopen_retained=True,
   screenshots={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in run.glob('ramp-*.png')},
   scope='Exact production menu in the existing native HMI graphics/input/platform emulator; no added menu observer or focus event. Host tests separately cover plugin recreation.')
 finally:
  try:
   subprocess.run([sys.executable,str(root/'quit.py'),a.run],check=True,timeout=15);report['qmp_quit_accepted']=True
  finally:(root/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report))

if __name__=='__main__':main()
