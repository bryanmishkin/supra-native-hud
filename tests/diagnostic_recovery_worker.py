"""Loopback-only production-worker recovery regression.

Captured cross-DID payloads inform the delayed-reply controls. Gateway routing,
response lifetime, startup refusal and all RPM/telemetry are disclosed models;
these are not original packet replays or proof of a physical incident's cause.
"""
import argparse,json,os,shutil,socket,struct,subprocess,tempfile,threading,time
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact

def packet(body):return struct.pack('>IH',len(body),1)+body
def reply(q):
 if q[2]==0x22:
  return b'\x12\xf4\x62'+q[3:]+{b'\x42\x05':b'\x64\x00',b'\x42\x01':b'\x63\x07',b'\x59\x40':b'\x0c'}[q[3:]]
 assert q[2]==1 and len(q)==4
 masks={0:bytes.fromhex('be3ea813'),32:bytes.fromhex('a007b011'),64:bytes.fromhex('fed08411')}
 return b'\x12\xf4\x41'+q[3:]+(masks[q[3]] if q[3] in masks else b'\x8f')

class Peer(V22Server):
 def __init__(self,root,case):
  super().__init__('gears',root);self.case=case;self.raw=[];self.events=[];self.pending=None;self.fired=False;self.current=None;self.closed=False;self.begin=time.clock_gettime(time.CLOCK_MONOTONIC)
 def rpm(self,c):
  self.current=c
  try:super().rpm(c)
  finally:self.current=None
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n);assert kind==1 and q[:2]==b'\xf4\x12'
  t=time.clock_gettime(time.CLOCK_MONOTONIC);self.raw.append(dict(at_ms=t*1000,request=q.hex(),connection=self.connections))
  if self.case in ('silent','stop-during-recovery') and t-self.begin>.6:
   if self.case=='stop-during-recovery' or t-self.begin<4:time.sleep(.115);return
  triggers={'cross-pressure':b'\xf4\x12\x22\x42\x01','overdue-reply':b'\xf4\x12\x22\x42\x01','cross-gear':b'\xf4\x12\x22\x59\x40','cross-standard':b'\xf4\x12\x01\x5c'}
  if not self.fired and t-self.begin>.6 and q==triggers.get(self.case):
   self.fired=True;self.pending=(reply(q),t+(.45 if self.case=='overdue-reply' else .14))
   self.events.append(dict(event='timed_out_request',at_ms=t*1000,request=q.hex()))
   # Reply becomes available after the client's100ms(50ms optional) budget.
   time.sleep(.115 if q[2]==0x22 else .065);return
  if self.pending:
   old,expires=self.pending;self.pending=None
   if t<expires:
    c.sendall(packet(old));self.events.append(dict(event='cross_connection_reply',at_ms=t*1000,hex=old.hex(),request=q.hex()));time.sleep(.012)
   else:self.events.append(dict(event='modeled_old_reply_expired',at_ms=t*1000))
  if self.case=='pressure-sentinel' and t-self.begin>.6 and q[2:]==b'\x22\x42\x05':
   c.sendall(packet(reply(q)[:-2]+b'\xff\xff'));return
  c.sendall(packet(reply(q)))
 def outage(self,permanent=False):
  time.sleep(.7);self.events.append(dict(event='gateway_refused',at_ms=time.clock_gettime(time.CLOCK_MONOTONIC)*1000))
  self.sockets[1].close()
  if self.current:
   try:self.current.shutdown(socket.SHUT_RDWR)
   except OSError:pass
  self.threads[1].join(2);assert not self.threads[1].is_alive()
  if permanent:return
  time.sleep(5)
  s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',6801));s.listen();s.settimeout(.1);self.sockets.append(s)
  th=threading.Thread(target=self.serve,args=(s,self.rpm),daemon=True);th.start();self.threads.append(th)
  self.events.append(dict(event='gateway_available',at_ms=time.clock_gettime(time.CLOCK_MONOTONIC)*1000))

def unique(items):
 d={}
 for k,v in items:assert k not in d,('duplicate',k);d[k]=v
 return d
def run(exe,profile,out,cases,reference=False,simulated_rpm_period_ms=0):
 out.mkdir(parents=True,exist_ok=False);summary=[]
 for case in cases:
  root=Path(tempfile.mkdtemp(prefix='diag-recovery-'));peer=Peer(root,case);control=None;feeder=None;feed_done=threading.Event()
  seconds=30 if case=='refused-permanent' else 9 if case=='refused' else 5 if case=='stop-during-recovery' else 7
  for suffix in ('.lock','.jsonl','.previous.jsonl'):
   f=root/('trip'+suffix);f.touch();f.chmod(0o600)
  env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
  env.update(SUPRA_TEST_DSI_LOG=str(root/'dsi.jsonl'),SUPRA_V22_TRIP_BASE=str(root/'trip'),SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
  if simulated_rpm_period_ms:
   # Explicit host-stub input for cadence-sensitive checks. This is neither
   # factory transport execution nor a vehicle response-time measurement.
   def source():
    while not feed_done.is_set():
     t=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000
     p=root/'rpm.new';p.write_text(f'4000 {t}\n');p.replace(root/'rpm')
     feed_done.wait(simulated_rpm_period_ms/1000)
   feeder=threading.Thread(target=source);feeder.start()
   while not (root/'rpm').exists():time.sleep(.001)
   env['SUPRA_TEST_RPM_FILE']=str(root/'rpm')
  if case=='cross-standard':
   pref=root/'display';pref.write_text('SUPRA-DISPLAY-21\ncolor=0\nslots=5,1,2,3,4\n');pref.chmod(0o600);env['SUPRA_V24_DISPLAY_FILE']=str(pref)
  peer.start()
  if case in ('refused','refused-permanent'):
   control=threading.Thread(target=peer.outage,args=(case=='refused-permanent',));control.start()
  try:
   started=time.clock_gettime(time.CLOCK_MONOTONIC)
   p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only',str(seconds),str(root/'journal')],env=env,capture_output=True,timeout=seconds+5)
   elapsed=time.clock_gettime(time.CLOCK_MONOTONIC)-started;(root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
   result=json.loads(p.stdout);assert p.returncode==0 and result['cleanup_verified'] and not peer.resources and not peer.errors,(case,result,p.stderr,peer.errors)
   pressure=[json.loads(l,object_pairs_hook=unique) for l in (root/'journal.pressure.jsonl').read_text().splitlines()]
   trips=[json.loads(l,object_pairs_hook=unique) for l in (root/'trip.jsonl').read_text().splitlines()]
   rows=[json.loads(l,object_pairs_hook=unique) for l in (root/'journal').read_text().splitlines()]
   frames=[r for r in rows if r.get('v2_frame')];gears=[r for r in rows if r.get('manual_gear')]
   stamps=[r['sample_ms'] for r in rows if 'rpm' in r and 'sample_ms' in r];gap=max(b-a for a,b in zip(stamps,stamps[1:]));assert gap<100,(case,gap)
   for r in frames:
    if r['boost_visible']:assert 0<=r['monotonic_ms']-r['absolute_ms']<=301 and 0<=r['monotonic_ms']-r['ambient_ms']<=301
   fatal=case in ('stop-during-recovery','refused-permanent')
   if fatal:assert not frames[-1]['boost_visible'] and not gears[-1]['valid']
   elif case=='pressure-sentinel':assert not frames[-1]['boost_visible'] and gears[-1]['valid']
   else:assert frames[-1]['boost_visible'] and gears[-1]['valid'],(case,frames[-1],gears[-1])
   failures=[r for r in pressure if r.get('boost_event')=='failure' or (r.get('gear_event') and r.get('read_failed')) or r.get('standard_error')]
   waits=[r for r in pressure if r.get('diagnostic_session_event')=='retry_wait']
   if not reference:
    # Every request type obeys every published shared recovery deadline.
    for f in [r for r in pressure if r.get('shared_retry_at_ms',0) and r.get('reason')]:
     begin=f.get('monotonic_ms',f['requested_ms']+f['elapsed_ms']);end=f['shared_retry_at_ms']
     assert not [q for q in peer.raw if begin+1<q['at_ms']<end-1],(case,'request during recovery',f)
    if case in ('cross-pressure','cross-gear','cross-standard'):
     assert peer.fired and not any(e['event']=='cross_connection_reply' for e in peer.events)
    if case=='overdue-reply':
     assert any(e['event']=='cross_connection_reply' for e in peer.events)
     assert any(r.get('reason')=='response_did' for r in failures)
     assert len(failures)>=2 and frames[-1]['boost_visible']
    if case in ('refused','refused-permanent'):
     assert any(r.get('system_error_name')=='ECONNREFUSED' for r in pressure)
    if case=='refused-permanent':
     times=[r['monotonic_ms'] for r in failures if r.get('system_error_name')=='ECONNREFUSED']
     assert times[-1]-times[0]>25000 and len(times)<25
     stopped=[r for r in trips if r.get('diagnostic_session_event')=='reader_stopped']
     assert len(stopped)==1 and stopped[0]['recovery_pending'] and stopped[0]['coalesced_failures']>0
   elif case.startswith('cross-'):assert any(e['event']=='cross_connection_reply' for e in peer.events)
   recovery_ms=None
   if case.startswith('cross-'):
    at=next(e['at_ms'] for e in peer.events if e['event']=='timed_out_request')
    recovery_ms=next(f['monotonic_ms']-at for f in frames if f['boost_visible'] and f['absolute_ms']>at+100 and f['ambient_ms']>at+100)
   if case=='refused':
    at=next(e['at_ms'] for e in peer.events if e['event']=='gateway_available')
    recovery_ms=next(f['monotonic_ms']-at for f in frames if f['boost_visible'] and min(f['absolute_ms'],f['ambient_ms'])>at)
    assert recovery_ms<2500,(case,recovery_ms)
   summary.append(dict(case=case,reference=reference,simulated_rpm_period_ms=simulated_rpm_period_ms,requests=len(peer.raw),connections=peer.connections,failures=len(failures),shared_wait_events=len(waits),recovery_ms=recovery_ms,max_rpm_gap_ms=gap,elapsed_seconds=elapsed,cleanup=True,final_boost=frames[-1]['boost_visible'],final_gear=gears[-1]['valid'],session_events=sum('diagnostic_session_event' in r for r in trips)))
  finally:
   feed_done.set()
   if feeder:feeder.join()
   if control:control.join()
   peer.close();(root/'requests.json').write_text(json.dumps(peer.raw,indent=2));(root/'peer-events.json').write_text(json.dumps(peer.events,indent=2));shutil.copytree(root,out/case)
  (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('exe',type=Path);p.add_argument('profile',type=Path);p.add_argument('out',type=Path);p.add_argument('--reference',action='store_true');p.add_argument('--simulated-rpm-period-ms',type=int,choices=(0,10),default=0);p.add_argument('--cases',nargs='+',default=['normal','cross-pressure','cross-gear','cross-standard','refused','refused-permanent','silent','pressure-sentinel','stop-during-recovery']);a=p.parse_args();run(a.exe.resolve(),a.profile.resolve(),a.out.resolve(),a.cases,a.reference,a.simulated_rpm_period_ms)
