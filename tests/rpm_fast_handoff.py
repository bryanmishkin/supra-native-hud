"""Bounded factory-yield and explicit STOP checks for the actual fast worker.
Uses a modeled DSI boundary and loopback RIC, not native HMI/receiver execution.
"""
import json,os,signal,socket,subprocess,sys,tempfile,time,shutil
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact
worker,profile,out=map(lambda p:Path(p).resolve(),sys.argv[1:]);out.mkdir(parents=True,exist_ok=False)
results=[]
for mode in ('factory-yield','signal-stop'):
 root=Path(tempfile.mkdtemp(prefix='hud-yield-'));server=V22Server('gears',root);server.start()
 try:
  env=dict(os.environ,SUPRA_TEST_DSI_LOG=str(root/'dsi.jsonl'),SUPRA_TEST_SOURCE_PERIOD_MS='0',SUPRA_TEST_SERVICE_MS='3')
  p=subprocess.Popen([str(worker),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','5',str(root/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  deadline=time.monotonic()+3
  while server.uploads<5 and time.monotonic()<deadline and p.poll() is None:time.sleep(.005)
  assert server.uploads>=5
  begin=time.monotonic()
  if mode=='factory-yield':
   with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(3);s.connect(str(root/'journal')+'.handoff');s.sendall(b'YIELD1\n');assert exact(s,6)==b'CLEAN\n'
  else:p.send_signal(signal.SIGTERM)
  stdout,stderr=p.communicate(timeout=4);result=json.loads(stdout)
  assert p.returncode==0 and result['cleanup_verified'] and not server.resources and not server.errors,(result,stderr,server.errors)
  assert result['reason']==('factory_navigation_request' if mode=='factory-yield' else 'signal'),result
  results.append(dict(mode=mode,cleanup_ms=(time.monotonic()-begin)*1000,result=result))
  (root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr)
 finally:
  server.close();shutil.copytree(root,out/mode);shutil.rmtree(root)
(out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
