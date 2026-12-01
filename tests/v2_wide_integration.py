"""Loopback-only wide worker: geometry, timed stop, signal and factory yield."""
import json,signal,socket,struct,subprocess,sys,tempfile,time
from pathlib import Path
from standalone_integration import Servers,exact
exe,profile,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=False)
results=[]
for mode in ('timed','signal','yield'):
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);server=Servers('normal',root/'trigger');server.expected_pixels=230*36;server.start()
  try:
   proc=subprocess.Popen([str(exe.resolve()),'--parked-v2-wide-guidance-stopped',str(profile.resolve()),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','2',str(root/'journal')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
   if mode!='timed':
    deadline=time.monotonic()+4
    while server.uploads<2 and time.monotonic()<deadline:time.sleep(.01)
    assert server.uploads>=2
    if mode=='signal':proc.send_signal(signal.SIGTERM)
    else:
     with socket.socket(socket.AF_UNIX) as control:
      control.settimeout(3);control.connect(str(root/'journal')+'.handoff');control.sendall(b'YIELD1\n');assert exact(control,6)==b'CLEAN\n'
   stdout,stderr=proc.communicate(timeout=8);r=json.loads(stdout)
   assert proc.returncode==0 and r['cleanup_verified'] and not server.errors and not server.resources,(r,stderr,server.errors)
   assert r['frames']>=2
   for method,b in server.requests:
    if method==3:assert struct.unpack_from('>HH',b,22)==(230,36)
   r['case']=mode;results.append(r);(out/(mode+'.jsonl')).write_text((root/'journal').read_text())
  finally:server.close()
(out/'summary.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))
