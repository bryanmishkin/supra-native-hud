"""Timestamped source -> selected uploaded pixels; not a physical display latency."""
import json,os,shutil,subprocess,sys,tempfile,threading,time
from pathlib import Path
from v22_integration import V22Server
class SelectionRecords(list):
 def __init__(self,server):super().__init__();self.server=server
 def append(self,item):
  super().append(item);method,body=item
  if method==14:
   rid=int.from_bytes(body[32:36],'big');pixels=self.server.resources.get(rid)
   if pixels:self.server.selections.append(dict(at=time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6,on=pixels[4*(3*230+220)]==255))
def run(exes,profile,out):
 out.mkdir(parents=True,exist_ok=False);results=[]
 for name,exe in exes:
  root=Path(tempfile.mkdtemp(prefix='v222-latency-'));dest=out/name;server=V22Server('gears',root);server.selections=[];server.requests=SelectionRecords(server);server.start();done=threading.Event();events=[]
  def source():
   start=time.monotonic();i=0
   while not done.is_set():
    at=time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6
    # Nonuniform intervals cross the old100ms drawing cadence at different phases.
    rpm=6600 if (i//5)%2 else 6300
    temp=root/'rpm-new';temp.write_text(f'{rpm} {int(at)}\n');temp.replace(root/'rpm')
    events.append(dict(at=at,rpm=rpm));i+=1;done.wait([.081,.099,.112,.087,.107][i%5])
  feeder=threading.Thread(target=source);feeder.start()
  try:
   while not (root/'rpm').exists():time.sleep(.001)
   env=dict(os.environ,SUPRA_TEST_RPM_FILE=str(root/'rpm'),SUPRA_V2_SHIFT_MODE='steady',SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
   p=subprocess.run([str(exe.resolve()),'--parked-v2-wide-combined-candidate',str(profile.resolve()),*(['127.0.0.1']*3),'test-only','10',str(root/'journal')],env=env,capture_output=True,timeout=16)
   (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr);result=json.loads(p.stdout)
   assert p.returncode==0 and result['cleanup_verified'] and not server.errors and not server.resources,(result,p.stderr)
   deltas=[]
   for before,after in zip(events,events[1:]):
    if before['rpm']>=6500 or after['rpm']<6500:continue
    selected=next((r for r in server.selections if r['at']>=after['at'] and r['on']),None)
    if not selected:continue
    delta=selected['at']-after['at'];assert delta<300,(name,delta);deltas.append(delta)
   assert len(deltas)>=9,deltas
   if name=='v222':assert max(deltas)<50,(name,deltas)
   results.append(dict(version=name,crossings=len(deltas),source_to_selection_request_ms=deltas,mean_ms=sum(deltas)/len(deltas),max_ms=max(deltas),cleanup=True,scope='host loopback selection request with uploaded shift pixels; excludes target scanout'))
  finally:
   done.set();feeder.join();server.close();(root/'source.json').write_text(json.dumps(events));(root/'selections.json').write_text(json.dumps(server.selections));shutil.copytree(root,dest)
 (out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
if __name__=='__main__':run([('v221',Path(sys.argv[1])),('v222',Path(sys.argv[2]))],Path(sys.argv[3]),Path(sys.argv[4]))
