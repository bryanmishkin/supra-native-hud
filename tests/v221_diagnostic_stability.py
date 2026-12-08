"""Production reader/renderer against bounded loopback faults; no car endpoints.
Recorded failure sequence is modeled, not an original packet replay.
"""
import argparse,json,os,shutil,socket,struct,subprocess,tempfile,time
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact

def packet(kind,body=b''):return struct.pack('>IH',len(body),kind)+body
class Peer(V22Server):
 def __init__(self,case,root):
  super().__init__('gears',root);self.case=case;self.control_sent=False;self.sent=[]
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n)
  assert kind==1 and q[:3]==b'\xf4\x12\x22' and len(q)==5
  did=int.from_bytes(q[3:],'big');assert did in (0x4205,0x4201,0x5940);self.order.append(did)
  if did==0x4205:self.cycle+=1
  t=time.monotonic()-self.begin
  self.sent.append(dict(t=t,did=did,connection=self.connections,cycle=self.cycle))
  if self.case=='recorded-sequence':
   if self.cycle==7 and did==0x5940:c.sendall(packet(0x41));return
   if 8<=self.cycle<=10 and did==0x4205:time.sleep(.108);return
   if self.cycle==11 and did==0x4205:c.shutdown(socket.SHUT_RDWR);return
  if self.case=='sustained' and did==0x4205 and .7<t<3.2:time.sleep(.108);return
  if not self.control_sent and self.cycle==7:
   if self.case=='gateway-error':self.control_sent=True;c.sendall(packet(0x41));return
   if self.case=='late-reply':
    self.control_sent=True;time.sleep(.14)
    try:c.sendall(packet(1,b'\x12\xf4\x62\x42\x05\x64\x00'))
    except OSError:pass
    return
   if self.case=='wrong-did':self.control_sent=True;c.sendall(packet(1,b'\x12\xf4\x62\x42\x01\x64\x00'));return
   if self.case=='unknown-zero':self.control_sent=True;c.sendall(packet(0x7777));return
   if self.case=='oversized':self.control_sent=True;c.sendall(struct.pack('>IH',8193,1));return
   if self.case=='alive':
    self.control_sent=True;c.sendall(packet(0x12,b'\x00\xf4'));assert exact(c,8)==bytes.fromhex('00000002001300f4')
  body=b'\x12\xf4\x62'+did.to_bytes(2,'big')+(b'\x0c' if did==0x5940 else (12800 if did==0x4205 else 25600).to_bytes(2,'big'))
  response=packet(2,q)+packet(1,body)
  if self.case=='duplicate-reply' and not self.control_sent and self.cycle==7:
   self.control_sent=True;response+=packet(1,body)
  if self.case=='fragmented':
   for chunk in (response[:2],response[2:7],response[7:13],response[13:]):c.sendall(chunk)
  else:c.sendall(response)
  if self.case=='close-after-reply':c.shutdown(socket.SHUT_RDWR)

def unique_keys(items):
 d={}
 for k,v in items:
  assert k not in d,('duplicate JSON key',k)
  d[k]=v
 return d

def run(exe,profile,out,cases,seconds=6,reference=False):
 out.mkdir(parents=True,exist_ok=False);results=[]
 for case in cases:
  root=Path(tempfile.mkdtemp(prefix='v221-'));dest=out/case;dest.mkdir()
  server=Peer(case,root);server.start()
  env=dict(os.environ,SUPRA_V22_TRIP_BASE=str(root/'trip'),SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
  for suf in ('.lock','.jsonl','.previous.jsonl'):
   f=root/('trip'+suf);f.touch();f.chmod(0o600)
  try:
   p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only',str(seconds),str(root/'journal')],env=env,capture_output=True,timeout=seconds+8)
   (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
   assert p.returncode==0,(case,'worker exit',p.returncode,p.stderr)
   result=json.loads(p.stdout);assert p.returncode==0 and result['cleanup_verified'] and not server.resources and not server.errors,(case,result,server.errors,p.stderr)
   pressure=[json.loads(x,object_pairs_hook=unique_keys) for x in (root/'journal.pressure.jsonl').read_text().splitlines()]
   # Only the preserved installed-version control has the known duplicate keys.
   trips=[json.loads(x,object_pairs_hook=dict if reference else unique_keys) for x in (root/'trip.jsonl').read_text().splitlines()]
   display=[json.loads(x) for x in (root/'journal').read_text().splitlines()]
   frames=[r for r in display if r.get('v2_frame')];failures=[r for r in pressure if r.get('boost_event')=='failure']
   recovery=[r for r in pressure if r.get('boost_event')=='recovered'];numeric=[r for r in frames if r['boost_visible']]
   assert numeric and frames[-1]['boost_visible'],(case,frames[-1])
   for r in numeric:assert 0<=r['monotonic_ms']-r['absolute_ms']<=301 and 0<=r['monotonic_ms']-r['ambient_ms']<=301
   samples=[r['sample_ms'] for r in display if 'rpm' in r and 'sample_ms' in r];gap=max(y-x for x,y in zip(samples,samples[1:]));assert gap<=200,(case,gap)
   durations=[];start=None
   for r in frames[3:]:
    if not r['boost_visible'] and start is None:start=r['monotonic_ms']
    if r['boost_visible'] and start is not None:durations.append(r['monotonic_ms']-start);start=None
   if case in ('normal','fragmented','alive'):
    assert not failures,(case,len(failures))
    if not reference:assert server.connections==1,(case,server.connections)
   if case=='gateway-error':assert any(r['stage']=='gateway_status' and r['reason']=='gateway_incorrect_control_word' and r['header_hex']=='000000000041' for r in failures)
   if case=='unknown-zero':assert any(r['reason']=='pressure frame length' for r in failures)
   if case=='oversized':assert any(r['reason']=='pressure frame length' and r['enet_length']==8193 for r in failures)
   if case=='duplicate-reply':assert not failures and server.connections==2,(len(failures),server.connections)
   if case=='wrong-did':assert any(r['reason']=='response_did' for r in failures)
   if case=='late-reply':assert failures and recovery and server.connections>=2
   if case=='recorded-sequence':assert len(failures)==4 and recovery and durations,(len(failures),durations)
   if case=='sustained':assert durations and max(durations)>1000
   results.append(dict(case=case,reference=reference,seconds=seconds,requests=len(server.order),connections=server.connections,pressure_failures=len(failures),recovery_events=len(recovery),unavailable_intervals_ms=durations,max_rpm_gap_ms=gap,cleanup=True,trip_events=len(trips)))
  finally:
   server.close();(root/'requests.json').write_text(json.dumps(server.sent,indent=2)+'\n')
   for f in root.iterdir():
    if f.is_file():shutil.copyfile(f,dest/f.name)
 (out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('exe',type=Path);p.add_argument('profile',type=Path);p.add_argument('out',type=Path);p.add_argument('--cases',nargs='+',default=['normal','fragmented','alive','gateway-error','unknown-zero','oversized','duplicate-reply','wrong-did','late-reply','recorded-sequence','sustained','close-after-reply']);p.add_argument('--seconds',type=int,choices=range(1,31),default=6);p.add_argument('--reference',action='store_true');a=p.parse_args();run(a.exe.resolve(),a.profile.resolve(),a.out.resolve(),a.cases,a.seconds,a.reference)
