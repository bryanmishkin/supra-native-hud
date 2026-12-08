"""Reused samples must expire on their original timestamp, even with flash wakes."""
import json,os,shutil,subprocess,sys,tempfile,time
from pathlib import Path
from v222_latency import SelectionRecords
from v22_integration import V22Server
exe,profile,out=map(lambda x:Path(x).resolve(),sys.argv[1:]);out.mkdir(parents=True,exist_ok=False)
root=Path(tempfile.mkdtemp(prefix='v222-stale-'));server=V22Server('gears',root);server.selections=[];server.requests=SelectionRecords(server);server.start()
def publish():
 t=time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6;p=root/'rpm-new';p.write_text(f'6600 {int(t)}\n');p.replace(root/'rpm');return t
try:
 publish();env=dict(os.environ,SUPRA_TEST_RPM_FILE=str(root/'rpm'),SUPRA_V2_SHIFT_MODE='flash',SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
 p=subprocess.Popen([str(exe),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','3',str(root/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 for i in range(6):time.sleep(.09);last=publish()
 stdout,stderr=p.communicate(timeout=2);ended=time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6
 (root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr);r=json.loads(stdout)
 assert p.returncode==2 and r['reason']=='rpm_transport:factory feed stale' and r['cleanup_verified'] and not server.resources and not server.errors,(r,stderr)
 assert ended-last<550,(ended,last)
 selected=[x['at']-last for x in server.selections if x['at']>=last];assert selected and max(selected)<=301,selected
 r.update(last_source_to_exit_ms=ended-last,last_source_to_last_selection_ms=max(selected),original_timestamp_preserved=True)
 (root/'result.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
finally:
 server.close()
 for f in root.iterdir():
  if f.is_file():shutil.copyfile(f,out/f.name)
