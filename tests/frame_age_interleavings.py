#!/usr/bin/env python3
"""Actual host worker; explicit loopback display/telemetry fixtures, no vehicle.

Delay one specific response below the 500 ms transport timeout. Keep the RPM
source changing on its independent monotonic clock. Retain failed controls.
"""
import argparse,json,os,shutil,subprocess,tempfile,threading,time,signal,socket
from pathlib import Path
from v22_integration import V22Server

class Peer(V22Server):
 def __init__(self,case,root):
  super().__init__('gears',root);self.case_name=case;self.injected=False;self.at=0;self.returned=0
 def ric(self,c):
  outer=self
  class Stream:
   def recv(self,n):return c.recv(n)
   def sendall(self,data):
    if len(data)>=16:
     method=int.from_bytes(data[2:4],'big');body=outer.requests[-1][1]
     if not outer.injected and outer.uploads>=3:
      rid=int.from_bytes(body[4:8],'big') if method==2 else 0
      previous=outer.requests[-2][0] if len(outer.requests)>1 else None
      pre=method==2 and rid not in outer.resources and previous!=8
      post=method==2 and rid in outer.resources
      match=(outer.case_name in ('precheck','precheck-source-loss') and pre) or (outer.case_name=='postupload' and post) or (outer.case_name=='selection' and method==14) or (outer.case_name.startswith('removal') and method==2 and rid not in outer.resources and previous==8)
      if match:
       outer.injected=True;outer.at=time.monotonic();time.sleep(.55 if outer.case_name.startswith('removal') else .35);outer.returned=time.monotonic()
    c.sendall(data)
  # Base peer fragments every reply. Accumulate writes to apply delay once at
  # the complete response boundary, rather than interpreting TCP fragments.
  class Complete(Stream):
   def __init__(self):self.pending=b''
   def sendall(self,data):
    self.pending+=data
    while len(self.pending)>=16:
     n=int.from_bytes(self.pending[4:8],'big')+8
     if len(self.pending)<n:return
     packet,self.pending=self.pending[:n],self.pending[n:];super().sendall(packet)
  super().ric(Complete())

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('worker','profile','out'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
 p.add_argument('--corrected',action='store_true');a=p.parse_args();a.out.mkdir(exist_ok=False,parents=True);result=[]
 for case in ('normal','precheck','postupload','selection','precheck-source-loss','removal','removal-stop','removal-yield'):
  root=Path(tempfile.mkdtemp(prefix='frame-age-'));peer=Peer(case,root);done=threading.Event();source=root/'rpm';failure=[]
  def feed():
   start=time.monotonic()
   try:
    while not done.is_set():
     if not (case=='precheck-source-loss' and peer.injected):
      t=time.monotonic();rpm=3000+int((t-start)*10)%25*100
      temp=root/'rpm.new';temp.write_text('%d %d\n'%(rpm,time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000));temp.replace(source)
     done.wait(.01)
   except Exception as e:failure.append(repr(e))
  thread=threading.Thread(target=feed);thread.start()
  while not source.exists():time.sleep(.001)
  peer.start()
  try:
   (root/'style').write_text('6\n')
   env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
   env.update(SUPRA_TEST_RPM_FILE=str(source),SUPRA_V23_STYLE_FILE=str(root/'style'))
   cmd=[str(a.worker),'--parked-v2-wide-combined-candidate',str(a.profile),*(['127.0.0.1']*3),'test-only','3',str(root/'journal')]
   if case in ('removal-stop','removal-yield'):
    proc=subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
     limit=time.monotonic()+4
     while not peer.injected and time.monotonic()<limit:time.sleep(.001)
     assert peer.injected
     if case=='removal-stop':proc.send_signal(signal.SIGTERM)
     else:
      with socket.socket(socket.AF_UNIX) as control:
       control.settimeout(3);control.connect(str(root/'journal.handoff'));control.sendall(b'YIELD1\n');assert control.recv(64)==b'CLEAN\n'
     stdout,stderr=proc.communicate(timeout=6);r=subprocess.CompletedProcess(cmd,proc.returncode,stdout,stderr)
    finally:
     if proc.poll() is None:proc.terminate();proc.wait(timeout=5)
   else:r=subprocess.run(cmd,env=env,capture_output=True,timeout=10)
   (root/'stdout').write_bytes(r.stdout);(root/'stderr').write_bytes(r.stderr)
   outcome=json.loads(r.stdout);events=[json.loads(l) for l in (root/'journal').read_text().splitlines()]
   expected='duration_complete' if case=='normal' or (case=='precheck' and a.corrected) else 'RPM stale'
   # A real source loss still withdraws; no timestamp substitution is allowed.
   if case.startswith('removal'):expected={'removal':'display_transport:read reply recovered','removal-stop':'signal','removal-yield':'factory_navigation_request'}[case]
   allowed=[expected,'rpm_transport:factory feed stale','invalid/stale RPM'] if case=='precheck-source-loss' else [expected]
   assert outcome['reason'] in allowed,(case,outcome)
   assert outcome['cleanup_verified'] and not peer.resources and not peer.errors,(case,peer.errors)
   if case!='normal':assert peer.injected and peer.returned-peer.at>=.35
   refreshed=[e for e in events if e.get('frame_refresh_after_precheck')]
   if case=='precheck' and a.corrected:
    assert refreshed
    e=refreshed[0];assert e['new_sample_ms']>e['old_sample_ms']
    assert any(x.get('frame_selected') and x['sample_ms']==e['new_sample_ms'] and 0<=x['source_to_ack_ms']<=300 for x in events)
   if case=='precheck-source-loss':assert not refreshed
   if case.startswith('removal'):assert any(e.get('display_io')=='resource_removal_confirmed_late' for e in events)
   if case=='precheck' and a.corrected:assert any(e.get('display_io')=='slow_call' for e in events)
   result.append(dict(case=case,passed=True,outcome=outcome,delay_ms=round((peer.returned-peer.at)*1000,3),
                      refreshes=refreshed,selected_frames=sum(bool(e.get('frame_selected')) for e in events),
                      slow_calls=[e for e in events if e.get('display_io')=='slow_call']))
   print(case,outcome['reason'],flush=True)
  finally:
   done.set();thread.join();peer.close();assert not failure,failure
   (root/'server.json').write_text(json.dumps(dict(errors=peer.errors,uploads=peer.uploads,remaining=list(peer.resources),injected=peer.injected,at=peer.at,returned=peer.returned)))
   shutil.copytree(root,a.out/case,ignore=shutil.ignore_patterns('*.handoff'));shutil.rmtree(root)
   (a.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
