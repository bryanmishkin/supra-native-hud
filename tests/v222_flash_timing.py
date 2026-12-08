"""Measure flash transitions in the actually selected loopback-uploaded pixels."""
import json,os,shutil,statistics,subprocess,sys,tempfile
from pathlib import Path
from v222_latency import SelectionRecords
from v22_integration import V22Server
baseline,worker,profile,out=map(lambda x:Path(x).resolve(),sys.argv[1:]);out.mkdir(parents=True,exist_ok=False);results=[]
for name,exe in (('v221',baseline),('v222',worker)):
 root=Path(tempfile.mkdtemp(prefix='v222-flash-'));server=V22Server('gears',root);server.selections=[];server.requests=SelectionRecords(server);server.start()
 try:
  p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','5',str(root/'journal')],env=dict(os.environ,SUPRA_V2_SHIFT_MODE='flash',SUPRA_V2_BOOST_ERRORS=str(root/'errors')),capture_output=True,timeout=12)
  (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr);r=json.loads(p.stdout)
  assert p.returncode==0 and r['cleanup_verified'] and not server.resources and not server.errors,(r,p.stderr)
  changes=[];previous=None
  for row in server.selections:
   if row['on']!=previous:changes.append(row['at']);previous=row['on']
  intervals=[b-a for a,b in zip(changes,changes[1:])][1:];assert len(intervals)>=30,len(intervals)
  error=max(abs(v-125) for v in intervals)
  if name=='v222':assert error<20,intervals
  results.append(dict(version=name,transitions=len(intervals),minimum_ms=min(intervals),maximum_ms=max(intervals),mean_ms=statistics.mean(intervals),maximum_error_from_125ms=error,scope='host loopback selected shift pixels; excludes target scanout'))
 finally:
  server.close();(root/'selections.json').write_text(json.dumps(server.selections));shutil.copytree(root,out/name)
(out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
