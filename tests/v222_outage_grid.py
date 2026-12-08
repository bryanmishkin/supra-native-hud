"""Phase/duration grid against real readers and a persistent loopback gateway."""
import argparse,json,os,shutil,struct,subprocess,tempfile,time
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact
class OutagePeer(V22Server):
 def __init__(self,root,phase,duration):
  super().__init__('gears',root);self.begin=None;self.phase=phase;self.duration=duration;self.events=[]
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n);assert kind==1 and q[:3]==b'\xf4\x12\x22'
  did=int.from_bytes(q[3:],'big');assert did in (0x4205,0x4201,0x5940)
  t=time.clock_gettime(time.CLOCK_MONOTONIC)
  if self.begin is None:self.begin=t
  elapsed=t-self.begin;failed=did!=0x5940 and self.phase<=elapsed<self.phase+self.duration
  self.events.append(dict(t=t,did=did,failed=failed,connection=self.connections))
  if failed:time.sleep(.108);return
  raw=b'\x81' if did==0x5940 else (25600).to_bytes(2,'big');body=b'\x12\xf4\x62'+q[3:]+raw;c.sendall(struct.pack('>IH',len(body),1)+body)
def run(a):
 a.out.mkdir(parents=True,exist_ok=False);results=[]
 for duration in (.3,1.,2.5,5.):
  for phase in (.71,.76,.81):
   for name,exe in (('v221',a.baseline),('v222',a.worker)):
    root=Path(tempfile.mkdtemp(prefix='v222-grid-'));dest=a.out/f'{duration}-{phase}-{name}';server=OutagePeer(root,phase,duration);server.start()
    try:
     p=subprocess.run([str(exe.resolve()),'--parked-v2-wide-combined-candidate',str(a.profile.resolve()),*(['127.0.0.1']*3),'test-only',str(int(duration+4)),str(root/'journal')],capture_output=True,timeout=duration+12)
     (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
     result=json.loads(p.stdout);assert p.returncode==0 and result['cleanup_verified'] and not server.resources and not server.errors,(result,p.stderr,server.errors)
     frames=[json.loads(l) for l in (root/'journal').read_text().splitlines() if '"v2_frame"' in l]
     ended=(server.begin+phase+duration)*1000
     fresh=[r for r in frames if r['boost_visible'] and r['absolute_ms']>=ended and r['ambient_ms']>=ended]
     assert fresh,(name,duration,phase)
     recovery=fresh[0]['monotonic_ms']-ended
     if name=='v222':assert recovery<900,(name,duration,phase,recovery)
     for r in frames:
      if r['boost_visible']:assert 0<=r['monotonic_ms']-r['absolute_ms']<=301 and 0<=r['monotonic_ms']-r['ambient_ms']<=301
     results.append(dict(version=name,duration=duration,phase=phase,recovery_after_peer_available_ms=round(recovery,2),failed_pressure_requests=sum(r['failed'] for r in server.events),connections=server.connections,cleanup=True))
    finally:
     server.close();(root/'requests.json').write_text(json.dumps(server.events,indent=2));shutil.copytree(root,dest)
    (a.out/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps(results))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('worker','baseline','profile','out'):p.add_argument(arg,type=Path)
 run(p.parse_args())
