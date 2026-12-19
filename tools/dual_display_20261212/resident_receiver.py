#!/usr/bin/env python3
"""Real resident, worker and producer with original paired receiver graphics.

Host Screen and telemetry are explicit fixtures. Factory PRE/request/ACK events
are injected into the existing SUPRA_TEST broker, not a vehicle or native factory
producer. Posted pixels alone feed the emulator video port. No receiver debugger.
"""
import argparse,hashlib,json,os,shutil,socket,struct,subprocess,sys,tempfile,threading,time,uuid
from pathlib import Path
from PIL import Image,ImageChops
from visible_progress import VisibleProgress
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','lab','build','baseline','reference','output'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--baseline-timeout',type=int,default=70,help='Bounded initialization only; exact factory pixels and native health remain required')
p.add_argument('--hold-seconds',type=int,default=0,help='Sustain Custom after proven initialization, retaining native supervision and actual screenshots')
p.add_argument('--trial-guard',type=Path,help='Host guard: exercise deadline-driven termination of the real process tree')
p.add_argument('--normal-boot-trial',action='store_true',help='Actual resident guard and production120s deadline; only host paths/telemetry/Screen/factory boundaries differ')
p.add_argument('--trial-seconds',type=int,default=30)
a=p.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
assert 30<=a.baseline_timeout<=240
assert 0<=a.hold_seconds<=180
assert 15<=a.trial_seconds<=120
assert not ((a.trial_guard or a.normal_boot_trial) and a.hold_seconds)
assert not (a.trial_guard and a.normal_boot_trial)
guarded=bool(a.trial_guard or a.normal_boot_trial)
if a.normal_boot_trial:a.trial_seconds=120
shutil.copy2(__file__,out/Path(__file__).name)
shutil.copy2(Path(__file__).with_name('visible_progress.py'),out/'visible_progress.py')
shutil.copy2(Path(__file__).with_name('telemetry_source.py'),out/'telemetry_source.py')
repo=Path(__file__).resolve().parents[2];runtime=a.lab.resolve()/'supra-mid'
sys.path[:0]=[str(root/'work/hmiemu-reference'),str(repo/'tools')]
from hmiemu.ports.pip_picture import pieces
from hmiemu.ports.someip_gate import ric_string
from pip_trial import allocation
ports=json.loads((runtime/'run/ports.json').read_text())
assert str(a.lab.resolve()) in subprocess.check_output(['ps','-p',str(ports['pid']),'-o','command='],text=True)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
profile=root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin'
assert sha(profile)=='f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791'
short=Path('/tmp/'+('supra-boot-trial-' if a.normal_boot_trial else 'supra-dual-trial-')+uuid.uuid4().hex[:16]) if guarded else Path(tempfile.mkdtemp(prefix='dual-resident-'))
if guarded:short.mkdir(mode=0o700)
release=short/'release';release.mkdir(mode=0o700)
(out/'temporary-owner.json').write_text(json.dumps(dict(path=str(short))))
for source,dest in ((a.build/'worker','supra-standalone-parked-qnx'),(a.build/'producer','supra-cluster-producer-qnx'),(profile,'supra-profile.bin')):shutil.copy2(source,release/dest)
if a.trial_guard:shutil.copy2(a.build/'resident',release/'supra-resident-qnx')
identities={str(f):sha(f) for f in (a.build/'worker',a.build/'resident',a.build/'producer',profile)}
(out/'identities.json').write_text(json.dumps(identities,indent=2)+'\n')
if a.trial_guard:(out/'guard-identity.json').write_text(json.dumps(dict(path=str(a.trial_guard.resolve()),sha256=sha(a.trial_guard.resolve()),seconds=a.trial_seconds))+'\n')
(out/'arguments.json').write_text(json.dumps(dict(argv=sys.argv,baseline_timeout=a.baseline_timeout,hold_seconds=a.hold_seconds),indent=2)+'\n')
base={s:Image.open(a.baseline/('00-baseline-'+s+'.png')).convert('RGB') for s in ('hud','cluster')}
refs={k:Image.open(a.reference/(k+'-09s-cluster.png')).convert('RGB').crop((960,132,1160,155)) for k in ('performance','health','custom')}
events=[];errors=[];proc=None;state=None;stop=threading.Event();posts=[];seq=0;source=[];completed=False;source_process=None
def wait(fn,limit=10):
 end=time.monotonic()+limit
 while time.monotonic()<end:
  health()
  if fn():return
  if proc and proc.poll() is not None:raise RuntimeError('resident exited '+str(proc.returncode))
  time.sleep(.05)
 raise TimeoutError('condition deadline')
def health():
 if source_process is not None and not stop.is_set() and source_process.poll() is not None:
  raise RuntimeError('Independent simulated telemetry publisher stopped')
 f=runtime.parent/'boot-events.jsonl'
 if f.exists():
  for line in f.read_text().splitlines():
   try:event=json.loads(line)
   except ValueError:continue # An incomplete final logging write is not an event.
   if event.get('event')=='state' and event.get('state')=='stopped':
    raise RuntimeError('Receiver process stopped: '+event.get('text','no reason recorded'))
 f=runtime/'run/q_ser0.txt'
 if f.exists():
  text=f.read_text(errors='replace')
  assert 'WDGM RequestReset' not in text,'Native watchdog reset request: receiver execution no longer qualifies'
  assert 'WDGM supervision failed' not in text,'Native supervision failure'
  assert 'gh_VC_StartCapture() failed' not in text,'Native capture restart failed'
def img(s):
 for i in range(30):
  try:return Image.open(runtime/f'out/{s}.png').convert('RGB')
  except OSError:time.sleep(.02)
 raise RuntimeError('no complete receiver image')
def clean():
 try:return all(ImageChops.difference(img(s),base[s]).getbbox() is None for s in base)
 except (OSError,RuntimeError):return False # Initial boot has not published both images.
def stable_clean():
 for _ in range(4):
  if not clean():return False
  time.sleep(.1)
 return True
def snap(label):
 row=dict(event=label,at_ns=time.monotonic_ns(),posts=len(posts))
 for s in base:
  f=out/(label+'-'+s+'.png');img(s).save(f);row[s+'_sha256']=sha(f)
 if state:
  for n in ('acceptance.json','admission.json','worker.starts','last-result','worker.result'):
   f=state/n
   if f.is_file():shutil.copy2(f,out/(label+'-'+n))
 events.append(row);(out/'events.json').write_text(json.dumps(events,indent=2)+'\n')
def title(k):return ImageChops.difference(img('cluster').crop((960,132,1160,155)),refs[k]).getbbox() is None
def shown(k,label,hud=True):
 # Teardown can briefly retain the old title while the HUD already withdrew.
 # Require a sustained complete destination state, not a transient matching crop.
 end=time.monotonic()+10;matches=0
 while time.monotonic()<end and matches<8:
  health()
  ok=title(k) and (ImageChops.difference(img('hud'),base['hud']).getbbox() is not None)==hud
  matches=matches+1 if ok else 0
  if proc.poll() is not None:raise RuntimeError('resident exited '+str(proc.returncode))
  time.sleep(.1)
 assert matches==8,'No stable requested display state'
 snap(label)
def setting(n,b):
 f=release/(n+'.new');f.write_text(b);f.chmod(0o600);f.replace(release/n)
def cluster(mode,layout=0):setting('cluster-display',f'SUPRA-CLUSTER-1\nmode={mode}\nlayout={layout}\nslots=0,4,8,1\n')
def exact(s,n):
 b=b''
 while len(b)<n:
  c=s.recv(n-len(b));assert c;b+=c
 return b
def command(h,b=b''):
 with socket.socket(socket.AF_UNIX) as s:s.settimeout(4);s.connect(str(state/'factory.sock'));s.sendall(h+b);return s.recv(64)
def factory(role,method,idle,ack=True):
 global seq
 seq+=1;b=struct.pack('>I',100 if role else 200)
 if method==9:
  ident,kind=(101,46) if role else (0x21000000,33)
  data=struct.pack('>IB',ident,kind)
  data+=struct.pack('>I',0xffffffff if idle else 109) if role else struct.pack('>IIBQQdI',0xffffffff,0xffffffff,0 if idle else 2,0,0,0.,0xffffffff)
  b+=struct.pack('>IBII',ident,kind,len(data),3 if role else 2)+data
 packet=struct.pack('>HHIHHBBBB',0xb00e if role else 0xb006,method,len(b)+8,1,seq,1,1,0,0)+b
 assert command(b'PRE1'+bytes([role,0,0,0]),struct.pack('>I',len(packet))+packet)==b'CLEAN\n'
 assert command(b'TESTREQ1',struct.pack('>I',len(packet))+packet)==b'OK\n'
 if ack:acknowledge(packet)
 return packet
def acknowledge(packet):
 b=packet[:4]+struct.pack('>I',8)+packet[8:14]+b'\x80\0'
 assert command(b'TESTACK1',struct.pack('>I',len(b))+b)==b'OK\n'
def idle(role):factory(role,9,True);factory(role,4,True)
def start_resident(number):
 global proc,state
 state=short/('state' if guarded else 'state'+str(number));
 if a.normal_boot_trial:
  state.mkdir(mode=0o700)
  request=release/'dual-trial-request';assert not request.exists();request.write_text('SUPRA-DUAL-BOOT-TRIAL-1\n120\n');request.chmod(0o600)
 stdout=(out/f'resident-{number}.stdout').open('w');stderr=(out/f'resident-{number}.stderr').open('w')
 argv=[str(a.trial_guard.resolve()),str(short),str(state),'test-only',str(a.trial_seconds)] if a.trial_guard else [str((a.build/'resident').resolve()),str(release),str(state),'test-only']
 proc=subprocess.Popen(argv,env=env,stdout=stdout,stderr=stderr)
 stdout.close();stderr.close();wait(lambda:(state/'ready').exists());time.sleep(.3)
 assert not (state/'worker.starts').exists(),'Drawing before factory admission'
 idle(0);idle(1)
def starts():return int((state/'worker.starts').read_text())
def stop_resident(number):
 assert command(b'STOPAPP1')==b'CLEAN\n';proc.wait(timeout=6);assert proc.returncode==0
 end=time.monotonic()+8
 while not stable_clean() and time.monotonic()<end:time.sleep(.1)
 assert stable_clean() and not (release/'disabled').exists()
 assert (state/'resident.status').read_text()=='STOPPED\n'
 for f in state.iterdir():
  if f.is_file():shutil.copy2(f,out/(f'resident-{number}-'+f.name))
def source_index():
 return int((short/'rpm.index').read_text())
def video_loop():
 sk=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);last=None
 try:
  while not stop.is_set():
   try:b=(short/'posted.bgra').read_bytes()
   except FileNotFoundError:last=None;time.sleep(.01);continue
   assert len(b)==800*480*4
   if b[:84]==last:time.sleep(.005);continue
   last=b[:84];raw=bytearray(864*480*4)
   for y in range(480):raw[y*864*4:y*864*4+3200]=b[y*3200:(y+1)*3200]
   n=int.from_bytes(b[:2],'big')
   for j,d in enumerate(pieces(bytes(raw),n)):
    sk.sendto(d,('127.0.0.1',ports['video']['port']))
    if j%24==23:time.sleep(.002)
   posts.append(dict(frame=n,at_ns=time.monotonic_ns(),sha256=hashlib.sha256(b).hexdigest()))
 except Exception as exc:errors.append(repr(exc))
 finally:sk.close()
env=dict(os.environ,SUPRA_TEST_RPM_FILE=str(short/'rpm'),SUPRA_TEST_DUAL_RIC_PORT=str(ports['someip']['tcp']['30502']),SUPRA_DUAL_TEST_SINK_PORT=str(ports['someip']['tcp']['30503']),SUPRA_DUAL_TEST_SD_PORT=str(ports['someip']['sd_port']),SUPRA_DUAL_TEST_SCREEN_FILE=str(short/'posted.bgra'),SUPRA_V24_DISPLAY_FILE=str(release/'display-profile'),SUPRA_MINIMAL_FILE=str(release/'minimal-display'))
for k in ('SUPRA_HUD_BROKER_SOCKET','SUPRA_HUD_HEARTBEAT','SUPRA_HUD_DISABLE_FILE','SUPRA_TEST_ISOLATED_PORTS'):env.pop(k,None)
for n,b in {'enabled':'permanent-preservation-test\n','dashboard-mode':'on\n','dashboard-style':'1\n','shift-mode':'flash\n','shift-rpm':'6500\n','shift-light-enabled':'on\n','tach-color':'3\n'}.items():setting(n,b)
preserved={n:(release/n).read_bytes() for n in ('enabled','dashboard-style','shift-mode','shift-rpm','shift-light-enabled','tach-color')}
cluster(0)
try:wait(stable_clean,a.baseline_timeout)
except Exception as exc:
 (out/'result.json').write_text(json.dumps(dict(passed=False,stage='factory-baseline',error=str(exc),drawing_started=False,scope=__doc__))+'\n')
 raise
with socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=5) as s:
 b=ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1)
 s.sendall(struct.pack('>HHIHHBBBB',0xb006,1,len(b)+8,0x5348,1,1,1,0,0)+b)
 while True:
  h=exact(s,16);length=int.from_bytes(h[4:8],'big');assert 8<=length<=65544;reply=h+exact(s,length-8)
  if h[:4]==bytes.fromhex('b0060001'):break
 allocation(reply);(out/'native-create-response.bin').write_bytes(reply)
source_command=[sys.executable,str(Path(__file__).with_name('telemetry_source.py')),
 '--path',str(short/'rpm'),'--log',str(out/'source.jsonl'),'--stop',str(short/'source.stop'),
 '--result',str(out/'source-result.json'),'--seconds','900','--period','0.1']
with (out/'source.stdout').open('w') as so,(out/'source.stderr').open('w') as se:
 source_process=subprocess.Popen(source_command,stdout=so,stderr=se)
(out/'source-owner.json').write_text(json.dumps(dict(pid=source_process.pid,argv=source_command))+'\n')
try:wait(lambda:(short/'rpm.index').exists())
except BaseException:
 (short/'source.stop').touch();source_process.wait(timeout=3)
 raise
threads=[threading.Thread(target=video_loop)]
for t in threads:t.start()
try:
 start_resident(1);wait(lambda:ImageChops.difference(img('hud'),base['hud']).getbbox() is not None)
 assert not posts;snap('01-mirror');n=starts();cluster(1,0)
 shown('performance','02-independent');assert starts()>n;n=starts()
 cluster(1,1);shown('health','03-health');assert starts()==n
 cluster(1,2);shown('custom','04-custom');assert starts()==n
 if guarded:
  # Deadline is owned by the guard, not a host STOP request or its SSH session.
  for role in range(2):
   factory(role,9,False);factory(role,4,False);wait(stable_clean);snap(f'guard-{role}-withdrawn')
   factory(role,9,True);factory(role,4,True);shown('custom',f'guard-{role}-returned')
  deadline=time.monotonic()+a.trial_seconds+12
  progress=VisibleProgress(out/'guard-visible-progress.jsonl')
  guard_dir=release/'dual-trial-evidence' if a.normal_boot_trial else short/'guard'
  while proc.poll() is None and time.monotonic()<deadline:
   health()
   # At the guard deadline withdrawal is expected. Before it, prove visible
   # changes instead of counting host posts or sampling at the RPM period.
   guard_events=guard_dir/'events.jsonl'
   stopping=guard_events.is_file() and 'graceful_stop_requested' in guard_events.read_text()
   if not stopping:
    assert title('custom'),'Cluster disappeared before the owned guard requested withdrawal'
    progress.observe(time.monotonic(),img('cluster').crop((829,125,1243,344)).tobytes(),source_index())
   time.sleep(.1)
  assert proc.poll()==0,'Guard deadline did not establish clean process completion'
  guard=json.loads((guard_dir/'result.json').read_text())
  assert guard['native_cleanup_recorded'] and guard['process_group_gone'] and not guard['forced_exit']
  assert 'graceful_stop_requested' in (guard_dir/'events.jsonl').read_text()
  assert guard['elapsed_ms']>=a.trial_seconds*1000
  end=time.monotonic()+8
  while not stable_clean() and time.monotonic()<end:health();time.sleep(.1)
  assert stable_clean();snap('guard-deadline-clean')
  assert all((release/n).read_bytes()==b for n,b in preserved.items())
  assert not errors
  completed=True
  raise SystemExit(0)
 if a.hold_seconds:
  began=time.monotonic();next_image=0;endurance=[];before_posts=len(posts)
  progress=VisibleProgress(out/'hold-visible-progress.jsonl')
  try:
   while time.monotonic()-began<a.hold_seconds:
    health();assert title('custom'),'Lost Custom title during sustained rendering'
    assert proc.poll() is None,'Resident exited during sustained rendering'
    elapsed=time.monotonic()-began
    progress.observe(time.monotonic(),img('cluster').crop((829,125,1243,344)).tobytes(),source_index())
    if elapsed>=next_image:
     entry=dict(elapsed_seconds=elapsed,posts=len(posts),images={})
     for display in base:
      f=out/(f'endurance-{len(endurance):03d}-{display}.png');img(display).save(f);entry['images'][display]=sha(f)
     endurance.append(entry);next_image=elapsed+1
    time.sleep(.1)
   assert len(posts)-before_posts>=a.hold_seconds*5,'Insufficient post progress'
   assert len({x['images']['cluster'] for x in endurance})>=2,'No observed changing cluster image'
  finally:
   (out/'endurance.json').write_text(json.dumps(dict(requested_seconds=a.hold_seconds,observed_seconds=time.monotonic()-began,posts=len(posts)-before_posts,samples=endurance),indent=2)+'\n')
 setting('dashboard-mode','off\n');wait(lambda:starts()>n);shown('custom','05-cluster-only',False)
 cluster(0);wait(stable_clean);wait(lambda:not json.loads((state/'acceptance.json').read_text())['worker_running']);snap('06-all-off')
 setting('dashboard-mode','on\n');wait(lambda:ImageChops.difference(img('hud'),base['hud']).getbbox() is not None);snap('07-mirror-return')
 cluster(1,2);shown('custom','08-independent-return')
 for i in range(6):
  role=i%2;before=starts();factory(role,9,False);factory(role,4,False);wait(stable_clean)
  wait(lambda:not json.loads((state/'acceptance.json').read_text())['worker_running'])
  assert json.loads((state/'last-result').read_text())['cleanup_verified'];snap(f'09-handoff-{i}-withdrawn')
  factory(role,9,True);pending=factory(role,4,True,False);time.sleep(.4);assert clean() and starts()==before
  acknowledge(pending);shown('custom',f'10-handoff-{i}-returned');assert starts()>before
  assert not (release/'disabled').exists()
 saved=(release/'cluster-display').read_bytes();stop_resident(1);snap('11-stopped')
 start_resident(2);shown('custom','12-resident-restart');assert (release/'cluster-display').read_bytes()==saved
 stop_resident(2);snap('13-final')
 assert all((release/n).read_bytes()==b for n,b in preserved.items())
 assert not errors
 completed=True
except BaseException as exc:
 if not completed:
  failure=dict(kind=type(exc).__name__,message=str(exc),events_completed=len(events),posts=len(posts))
  for display in base:
   try:
    f=out/('failure-'+display+'.png');img(display).save(f);failure[display+'_sha256']=sha(f)
   except Exception as capture_error:failure[display+'_capture_error']=type(capture_error).__name__
  frame=short/'posted.bgra'
  if frame.exists():shutil.copy2(frame,out/'failure-posted.bgra');failure['posted_sha256']=sha(frame)
  (out/'failure.json').write_text(json.dumps(failure,indent=2)+'\n')
 raise
finally:
 if proc and proc.poll() is None:proc.terminate();proc.wait(timeout=8)
 stop.set();(short/'source.stop').touch()
 source_process.wait(timeout=3);assert source_process.returncode==0
 source=[json.loads(line) for line in (out/'source.jsonl').read_text().splitlines()]
 for t in threads:t.join(5)
 assert not any(t.is_alive() for t in threads)
 (out/'posted-frames.json').write_text(json.dumps(posts,indent=2)+'\n');(out/'source.json').write_text(json.dumps(source,indent=2)+'\n')
 for folder in [release]+list(short.glob('state*'))+([short/'guard'] if a.trial_guard else []):
  for f in folder.rglob('*'):
   if f.is_file() and f.name not in ('supra-profile.bin','supra-standalone-parked-qnx','supra-cluster-producer-qnx','supra-resident-qnx'):
    d=out/'retained'/f.relative_to(short);d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,d)
 resets=(runtime/'run/q_ser0.txt').read_text(errors='replace').count('WDGM RequestReset')
 (out/'result.json').write_text(json.dumps(dict(passed=completed and len(events)==(9 if guarded else 23) and not errors and clean() and not resets,events=len(events),posts=len(posts),errors=errors,native_reset_requests=resets,guard_deadline_test=guarded,normal_boot_guard=a.normal_boot_trial,originals_unchanged=all(sha(Path(f))==h for f,h in identities.items()),scope=__doc__),indent=2)+'\n')
print((out/'result.json').read_text())
assert json.loads((out/'result.json').read_text())['passed']
