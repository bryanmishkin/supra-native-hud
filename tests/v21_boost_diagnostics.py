"""Actual worker against loopback failures; keep original journals and recovery."""
import json,os,struct,subprocess,sys,tempfile,time
from pathlib import Path
from v2_integration import V2Servers,exact
class DiagnosticServer(V2Servers):
 def rpm(self,c):
  if self.boost_mode not in ('eof','bad-length','pending-timeout','body-timeout'):return super().rpm(c)
  h=exact(c,6);n,kind=struct.unpack('>IH',h);q=exact(c,n);assert kind==1 and q[2:]==b'\x22\x42\x05';self.pressures+=1
  if self.boost_mode=='eof':return
  if self.boost_mode=='bad-length':c.sendall(struct.pack('>IH',9000,1));return
  if self.boost_mode=='pending-timeout':c.sendall(bytes.fromhex('00000005000112f47f2278'));time.sleep(.12);return
  c.sendall(struct.pack('>IH',7,1));time.sleep(.12)
def run(exe,profile,out):
 out.mkdir(exist_ok=False);results=[]
 cases={'unavailable':('validate','uds_negative_response',0x4205),'wrong-did':('validate','response_did',0x4205),'sentinel':('validate','raw_sentinel',0x4205),'timeout':('read_header','I/O deadline',0x4205),'partial':('read_header','I/O deadline',0x4201),'eof':('read_header','receive',0x4205),'bad-length':('read_header','pressure frame length',0x4205),'pending-timeout':('read_header','I/O deadline',0x4205),'body-timeout':('read_body','I/O deadline',0x4205),'drop-recover':('read_header','I/O deadline',0x4205),'log-unavailable':None}
 for mode,expected in cases.items():
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);server=DiagnosticServer('unavailable' if mode=='log-unavailable' else mode,root/'trigger');server.expected_pixels=230*36;server.start()
   errors=root/'errors';env=dict(os.environ,SUPRA_V2_BOOST_ERRORS=str(errors))
   if mode=='log-unavailable':errors.mkdir()
   try:
    p=subprocess.run([str(exe), '--parked-v2-wide-combined-candidate',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','4' if mode=='drop-recover' else '2',str(root/'journal')],env=env,capture_output=True,timeout=9)
    report=json.loads(p.stdout);assert p.returncode==0 and report['cleanup_verified'] and not server.resources and not server.errors,(mode,p.stderr,report)
    rows=[json.loads(x) for x in (root/'journal.pressure.jsonl').read_text().splitlines()];events=[r for r in rows if r.get('boost_event')=='failure'];assert events
    if expected:
     stage,reason,did=expected;r=events[0];assert (r['stage'],r['reason'],r['did'])==(stage,reason,did),(mode,r)
     assert r['cycle_elapsed_ms']>=0 and r['worker_pid']>0 and r['reader_start_ms']<=r['monotonic_ms']
     assert errors.is_file();persisted=[json.loads(x) for x in errors.read_text().splitlines()];assert persisted and len(errors.read_bytes())<=65536
    else:assert b'retention unavailable' in p.stderr and any(r.get('boost_log_error') for r in rows)
    if mode=='unavailable':assert events[0]['payload_hex']=='7f2231'
    if mode=='pending-timeout':assert events[0]['pending_responses']==1 and events[0]['payload_hex']=='7f2278'
    if mode=='eof':assert events[0]['system_errno']==0
    if mode=='partial':assert events[0]['absolute_obtained'] and not events[0]['ambient_obtained']
    if mode=='drop-recover':assert any(r.get('boost_event')=='recovered' for r in rows) and any(r.get('boost_event')=='recovered' for r in persisted)
    frames=[json.loads(x) for x in (root/'journal').read_text().splitlines()];samples=[r['sample_ms'] for r in frames if 'rpm' in r and 'sample_ms' in r];gap=max(b-a for a,b in zip(samples,samples[1:]));assert len(samples)>=15 and gap<=200,(mode,gap)
    dest=out/mode;dest.mkdir()
    for f in root.iterdir():
     if f.is_file():(dest/f.name).write_bytes(f.read_bytes())
    (dest/'stderr').write_bytes(p.stderr);(dest/'result.json').write_bytes(p.stdout)
    results.append({'case':mode,'failures':len(events),'max_rpm_gap_ms':gap,'cleanup_verified':True})
   finally:server.close()
 (out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
if __name__=='__main__':run(*(Path(x).resolve() for x in sys.argv[1:4]))
