"""Loopback-only wide worker: geometry, timed stop, signal and factory yield."""
import os,json,signal,socket,struct,subprocess,sys,tempfile,time
from pathlib import Path
from standalone_integration import Servers,exact
exe,profile,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=False)
sport=len(sys.argv)>4 and sys.argv[4]=='--sport'
results=[]
for mode in (('timed','signal','yield','stale','flash','rpm-stale','ramp') if sport else ('timed','signal','yield')):
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);server=Servers('normal',root/'trigger');server.expected_pixels=230*36;server.start()
  try:
   proc=subprocess.Popen([str(exe.resolve()),'--parked-v2-wide-sport-candidate' if sport else '--parked-v2-wide-guidance-stopped',str(profile.resolve()),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','2',str(root/'journal')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=dict(os.environ,SUPRA_V2_SHIFT_MODE='flash' if mode=='flash' else 'steady',**({'SUPRA_TEST_SPORT_STALE':'1'} if mode=='stale' else {'SUPRA_TEST_FEED_STALE':'1'} if mode=='rpm-stale' else {'SUPRA_TEST_RPM_RAMP':'1'} if mode=='ramp' else {})))
   if mode not in ('timed','stale','flash','rpm-stale','ramp'):
    deadline=time.monotonic()+4
    while server.uploads<1 and time.monotonic()<deadline:time.sleep(.01)
    assert server.uploads>=1
    time.sleep(.2) # Interrupt during the identical-frame suppression window.
    if mode=='signal':proc.send_signal(signal.SIGTERM)
    else:
     with socket.socket(socket.AF_UNIX) as control:
      control.settimeout(3);control.connect(str(root/'journal')+'.handoff');control.sendall(b'YIELD1\n');assert exact(control,6)==b'CLEAN\n'
   stdout,stderr=proc.communicate(timeout=8);r=json.loads(stdout)
   assert proc.returncode==(2 if mode=='rpm-stale' else 0) and r['cleanup_verified'] and not server.errors and not server.resources,(r,stderr,server.errors)
   assert r['frames']>=1
   for method,b in server.requests:
    if method==3:assert struct.unpack_from('>HH',b,22)==(230,36)
   if sport:
    events=[json.loads(line) for line in (root/'journal').read_text().splitlines()]
    values=[e for e in events if e.get('factory_sport')]
    assert values and any(v['power_valid'] and v['torque_valid'] and v['power']==403.2 and v['torque']==320 for v in values)
    if mode=='stale':assert any(not v['power_valid'] and not v['torque_valid'] for v in values)
   if mode=='timed':assert 3<=server.uploads<=6,server.uploads
   if mode=='flash':assert server.uploads>=10,server.uploads
   if mode=='ramp':
    assert server.uploads>=15,server.uploads
    rpms=[e['rpm'] for e in events if 'rpm' in e]
    assert len(set(rpms))>=15 and all(a<=b for a,b in zip(rpms,rpms[1:]))
   r['uploads']=server.uploads;r['case']=mode;results.append(r);(out/(mode+'.jsonl')).write_text((root/'journal').read_text())
  finally:server.close()
(out/'summary.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))
