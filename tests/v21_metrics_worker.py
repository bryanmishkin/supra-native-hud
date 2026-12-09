"""Real host worker; fixed loopback protocol peer, simulated diagnostic values."""
import argparse,json,os,shutil,struct,subprocess,tempfile,threading,time,sys
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from analyze_metric_timing import analyze
class Peer(V22Server):
 def __init__(self,root,case):super().__init__('gears',root);self.case=case;self.raw=[];self.begin=time.monotonic()
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n);assert kind==1 and q[:2]==b'\xf4\x12'
  self.raw.append(dict(at=time.monotonic(),hex=q.hex(),connection=self.connections))
  # Disclosed response latency, not captured vehicle traffic. Three healthy
  # primary replies can exceed the old50ms admission budget without failing.
  if q[2]==0x22 and (self.case=='slow-primary' or (self.case=='slow-after-warmup' and time.monotonic()-self.begin>1.2)):
   time.sleep(.025)
  if q[2]==1:
   assert len(q)==4;pid=q[3]
   if pid in (0,32,64):
    masks={0:'be3ea813',32:'a007b011',64:'fed08411'}
    payload=bytes((0x41,pid))+bytes.fromhex('00000000' if self.case=='unsupported' else masks[pid])
   else:
    assert pid in (5,0x0d,0x33,0x42,0x5c)
    if self.case=='silent':time.sleep(.065);return
    data={5:b'\x88',0x0d:b'\x50',0x33:b'\x63',0x42:b'\x39\xf8',0x5c:b'\x8f'}[pid]
    payload=bytes((0x41,pid))+data
    if self.case=='wrong-reply' or (self.case=='bad-speed' and pid==0x0d):payload=b'\x41\x11\x88'
   body=b'\x12\xf4'+payload
  else:
   assert q[2]==0x22;did=int.from_bytes(q[3:],'big');assert did in (0x4205,0x4201,0x5940)
   body=b'\x12\xf4\x62'+q[3:]+(b'\x84' if did==0x5940 else (25600).to_bytes(2,'big'))
  c.sendall(struct.pack('>IH',len(body),1)+body)

def run(exe,profile,out,cases=None,expect_starvation=False):
 out.mkdir(parents=True,exist_ok=False);summary=[]
 for case in cases or ('defaults','all-extra','one-extra','unsupported','silent','wrong-reply','bad-speed','slow-primary','slow-after-warmup'):
  root=Path(tempfile.mkdtemp(prefix='v21-fields-'));peer=Peer(root,case);done=threading.Event()
  def source():
   i=0
   while not done.is_set():
    t=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000
    p=root/'rpm.new';p.write_text(f'{4000+(i%10)*50} {t}\n');p.replace(root/'rpm');i+=1;done.wait(.01)
  feeder=threading.Thread(target=source);peer.start();feeder.start()
  try:
   slots='0,1,2,3,4' if case=='defaults' else '5,5,5,5,5' if case=='one-extra' else '5,6,7,8,9'
   pref=root/'display';pref.write_text(f'SUPRA-DISPLAY-21\ncolor=12\nslots={slots}\n');pref.chmod(0o600)
   (root/'style').write_text('1\n')
   env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
   env.update(SUPRA_TEST_RPM_FILE=str(root/'rpm'),SUPRA_TEST_DSI_LOG=str(root/'dsi.jsonl'),SUPRA_V24_DISPLAY_FILE=str(pref),SUPRA_V23_STYLE_FILE=str(root/'style'),SUPRA_V21_METRIC_TIMING='1',SUPRA_V22_TRIP_BASE=str(root/'trip'),SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
   while not (root/'rpm').exists():time.sleep(.001)
   p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','4',str(root/'journal')],env=env,capture_output=True,timeout=10)
   (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
   result=json.loads(p.stdout);assert p.returncode==0 and result['cleanup_verified'] and not peer.resources and not peer.errors,(case,result,p.stderr,peer.errors)
   pids=[bytes.fromhex(r['hex'])[3] for r in peer.raw if bytes.fromhex(r['hex'])[2]==1]
   if case=='defaults':assert not pids
   elif case=='unsupported':assert pids==[0]
   elif case=='one-extra':assert set(pids)=={0,32,64,0x5c}
   elif not expect_starvation:assert pids[:3]==[0,32,64]
   rows=[json.loads(x) for x in (root/'journal').read_text().splitlines()];frames=[r for r in rows if 'metric_frame' in r]
   observed={s['metric'] for f in frames for s in f['sources'] if s['valid']}
   if case=='bad-speed':assert observed=={5,6,7,9},observed
   if expect_starvation:
    assert case in ('slow-primary','slow-after-warmup')
    if case=='slow-primary':assert not pids and not observed,(pids,observed)
    else:assert observed=={5,6,7,8,9} and not any(s['valid'] for s in frames[-1]['sources'])
   elif case in ('all-extra','slow-primary','slow-after-warmup'):
    assert observed=={5,6,7,8,9},observed
    warm=frames[0]['render_ms']+1500
    assert all(s['valid'] for f in frames if f['render_ms']>warm for s in f['sources']), 'Healthy inputs expired under optional scheduling'
    speed_times=[r['at'] for r in peer.raw if r['hex']=='f412010d']
    assert max(b-a for a,b in zip(speed_times,speed_times[1:]))<.45
   if case in ('slow-primary','slow-after-warmup'):
    primary=[r for r in rows if r.get('v2_frame')]
    gears=[r for r in rows if r.get('manual_gear')]
    assert primary[-1]['boost_visible'] and gears[-1]['valid'], 'Primary readings failed'
   if case in ('silent','wrong-reply','unsupported'):assert not observed,observed
   stamps=[r['sample_ms'] for r in rows if 'rpm' in r and 'sample_ms' in r];gap=max(b-a for a,b in zip(stamps,stamps[1:]));assert gap<100,(case,gap)
   timing=analyze(root/'journal');assert not timing['unfinished_frames']
   (root/'requests.json').write_text(json.dumps(peer.raw,indent=2));(root/'timing.json').write_text(json.dumps(timing,indent=2))
   summary.append(dict(case=case,cleanup=True,expected_starvation=expect_starvation,standard_requests=len(pids),standard_pids=sorted(set(pids)),valid_metrics=sorted(observed),final_valid_metrics=sorted(s['metric'] for s in frames[-1]['sources'] if s['valid']),max_consumed_rpm_gap_ms=gap,connections=peer.connections,timing=timing))
  finally:
   done.set();feeder.join();peer.close();shutil.copytree(root,out/case)
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('exe',type=Path);p.add_argument('profile',type=Path);p.add_argument('out',type=Path);p.add_argument('--cases',nargs='+');p.add_argument('--expect-starvation',action='store_true');a=p.parse_args()
 run(a.exe.resolve(),a.profile.resolve(),a.out.resolve(),a.cases,a.expect_starvation)
