"""Whole diagnostic gateway loss/recovery: refused TCP and silent accepted stream."""
import json,os,shutil,socket,struct,subprocess,sys,tempfile,threading,time
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact
class Gateway(V22Server):
 def __init__(self,root,mode):super().__init__('gears',root);self.outage_mode=mode;self.current=None;self.request_log=[];self.witnesses=[]
 def rpm(self,c):
  self.current=c
  try:super().rpm(c)
  finally:self.current=None
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n);assert kind==1 and q[:3]==b'\xf4\x12\x22';did=int.from_bytes(q[3:],'big');assert did in (0x4205,0x4201,0x5940)
  t=time.clock_gettime(time.CLOCK_MONOTONIC);self.request_log.append(dict(t=t,did=did))
  if self.outage_mode=='silent' and self.witnesses and self.witnesses[-1]['state']=='unavailable':time.sleep(.108);return
  body=b'\x12\xf4\x62'+q[3:]+(b'\x81' if did==0x5940 else (25600).to_bytes(2,'big'));c.sendall(struct.pack('>IH',len(body),1)+body)
 def control(self):
  time.sleep(1);self.witnesses.append(dict(state='unavailable',at=time.clock_gettime(time.CLOCK_MONOTONIC)))
  if self.outage_mode=='refused':
   self.sockets[1].close()
   if self.current:
    try:self.current.shutdown(socket.SHUT_RDWR)
    except OSError:pass
   self.threads[1].join(2);assert not self.threads[1].is_alive()
  time.sleep(12)
  if self.outage_mode=='refused':
   s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',6801));s.listen();s.settimeout(.1);self.sockets.append(s)
   t=threading.Thread(target=self.serve,args=(s,self.rpm),daemon=True);t.start();self.threads.append(t)
  self.witnesses.append(dict(state='available',at=time.clock_gettime(time.CLOCK_MONOTONIC)))
exe,profile,out=map(lambda x:Path(x).resolve(),sys.argv[1:]);out.mkdir(parents=True,exist_ok=False);summary=[]
for mode in ('refused','silent'):
 root=Path(tempfile.mkdtemp(prefix='v222-gateway-'));server=Gateway(root,mode);server.start();control=threading.Thread(target=server.control);control.start()
 try:
  p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','17',str(root/'journal')],env=dict(os.environ,SUPRA_V2_BOOST_ERRORS=str(root/'errors')),capture_output=True,timeout=23)
  control.join();(root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr);r=json.loads(p.stdout)
  assert p.returncode==0 and r['cleanup_verified'] and not server.resources and not server.errors,(r,p.stderr,server.errors)
  rows=[json.loads(l) for l in (root/'journal').read_text().splitlines()];frames=[r for r in rows if r.get('v2_frame')];gears=[r for r in rows if r.get('manual_gear')]
  recovered_at=server.witnesses[-1]['at']*1000
  assert not all(r['boost_visible'] for r in frames) and frames[-1]['boost_visible']
  assert any(not r['valid'] for r in gears) and gears[-1]['valid']
  recovery=next(r['monotonic_ms']-recovered_at for r in frames if r['boost_visible'] and r['absolute_ms']>=recovered_at and r['ambient_ms']>=recovered_at)
  assert 0<=recovery<1000,recovery
  r.update(mode=mode,outage_seconds=12,recovery_ms=recovery,gear_recovered=True,diagnostic_connections=server.connections)
  summary.append(r)
 finally:
  server.close();control.join();(root/'requests.json').write_text(json.dumps(server.request_log));(root/'availability.json').write_text(json.dumps(server.witnesses));shutil.copytree(root,out/mode)
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
