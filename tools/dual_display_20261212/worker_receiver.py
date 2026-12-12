#!/usr/bin/env python3
"""Actual dual worker/producer against stock paired receiver, offline only.

Factory telemetry/admission and Screen OS calls are disclosed host fixtures.
The renderer, process channel, ScreenOutput preparation, B009 client and B006
worker are production source; only posted bytes enter the receiver video input.
"""
import argparse,hashlib,json,os,shutil,socket,struct,subprocess,sys,tempfile,threading,time
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser(description=__doc__)
for name in ('workspace','lab','build','baseline','output'):p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--producer',type=Path)
p.add_argument('--native-menu-result',type=Path)
p.add_argument('--title-reference',type=Path,help='Require saved native title correspondence; a successful ACK/cleanup alone is insufficient')
p.add_argument('--switch-layouts',action='store_true')
p.add_argument('--timing-source',action='store_true')
p.add_argument('--record',action='store_true',help='Save actual complete receiver screenshots every250ms; sampled recording only')
p.add_argument('--handoff-after',type=float,default=0)
p.add_argument('--expect-producer-failure',action='store_true')
p.add_argument('--duration',type=int,default=12)
p.add_argument('--continuous',action='store_true',help='Use existing continuous worker contract with explicit loopback admission/heartbeat fixtures')
p.add_argument('--cases',default='mirror,performance,health,custom,cluster-only,mirror-return')
a=p.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2];producer=(a.producer or a.build/'producer').resolve()
sys.path[:0]=[str(root/'work/hmiemu-reference'),str(repo/'tools')]
from hmiemu.ports.pip_picture import pieces
from hmiemu.ports.someip_gate import ric_string
from pip_trial import allocation
runtime=a.lab.resolve()/'supra-mid';ports=json.loads((runtime/'run/ports.json').read_text())
owner=subprocess.check_output(['ps','-p',str(ports['pid']),'-o','command='],text=True);assert str(a.lab.resolve()) in owner and '-m hmiemu run supra-mid' in owner
assert json.loads((a.lab/'identity.json').read_text())['hmiemu_revision']=='4323d0bd9c0cc57b5239618a5ed2f24f325939c6'
profile=root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin';assert hashlib.sha256(profile.read_bytes()).hexdigest()=='f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791'
short=Path(tempfile.mkdtemp(prefix='dual-worker-'));(out/'temporary-owner.json').write_text(json.dumps(dict(path=str(short))))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def native_health():
 text=(runtime/'run/q_ser0.txt').read_text(errors='replace')
 if 'WDGM RequestReset' in text:
  (out/'native-health-refusal.json').write_text(json.dumps(dict(reason='Native watchdog requested reset; receiver execution does not qualify',at_ns=time.monotonic_ns()))+'\n')
  raise RuntimeError('Native watchdog reset request')
def capture(name):
 d={}
 for panel in ('hud','cluster'):
  for i in range(30):
   try:im=Image.open(runtime/f'out/{panel}.png').convert('RGB');im.load();break
   except OSError:time.sleep(.05)
  im.save(out/f'{name}-{panel}.png');d[panel]=hashlib.sha256(im.tobytes()).hexdigest()
 return d
def baseline(timeout=30):
 count=0;end=time.monotonic()+timeout
 while count<6 and time.monotonic()<end:
  native_health()
  try:
   equal=all(ImageChops.difference(Image.open(runtime/f'out/{s}.png').convert('RGB'),Image.open(a.baseline/f'00-baseline-{s}.png').convert('RGB')).getbbox() is None for s in ('hud','cluster'))
  except OSError:equal=False
  count=count+1 if equal else 0;time.sleep(.2)
 return count==6
def exact(s,n):
 b=b''
 while len(b)<n:
  c=s.recv(n-len(b));assert c;b+=c
 return b
assert baseline(60),'No stable factory baseline: no drawing performed'
with socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=5) as s:
 b=ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1)
 s.sendall(struct.pack('>HHIHHBBBB',0xb006,1,len(b)+8,0x5348,1,1,1,0,0)+b)
 while True:
  h=exact(s,16);length=int.from_bytes(h[4:8],'big');assert 8<=length<=65544;reply=h+exact(s,length-8)
  if h[:4]==bytes.fromhex('b0060001'):break
 allocation(reply);(out/'native-create-response.bin').write_bytes(reply)
identities={str(x):sha(x) for x in (a.build/'worker',producer,profile)}
(out/'identities.json').write_text(json.dumps(identities,indent=2)+'\n')
results=[];errors=[]
cases={'mirror':(1,0,0,1),'performance':(1,1,0,1),'health':(1,1,1,9),'custom':(1,1,2,6),'cluster-only':(0,1,1,1),'mirror-return':(1,0,0,9)}
for name in a.cases.split(','):
 hud,mode,layout,style=cases[name];run=out/name;run.mkdir();assert baseline(),name
 for file,body in {'dashboard-mode':('on\n' if hud else 'off\n'),'cluster-display':f'SUPRA-CLUSTER-1\nmode={mode}\nlayout={layout}\nslots=0,4,8,1\n','dashboard-style':f'{style}\n','shift-light-enabled':'on\n','shift-rpm':'6500\n','shift-mode':'steady\n','tach-color':'0\n'}.items():
  (short/file).write_text(body);(short/file).chmod(0o600)
 if name=='custom' and a.native_menu_result:
  proof=json.loads(a.native_menu_result.read_text());assert proof['passed'];raw=bytes.fromhex(proof['cluster_preference_hex']);assert raw==proof['cluster_preference'].encode();(short/'cluster-display').write_bytes(raw);(run/'native-menu-source.json').write_text(json.dumps(dict(source=str(a.native_menu_result.resolve()),sha256=sha(a.native_menu_result),preference_hex=raw.hex()),indent=2)+'\n')
 backing=short/'posted.bgra';video_log=[];stop=threading.Event();video_errors=[]
 def forward():
  sk=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);last=None
  try:
   while not stop.is_set():
    try:b=backing.read_bytes()
    except FileNotFoundError:time.sleep(.01);continue
    assert len(b)==800*480*4
    if b[:84]==last:time.sleep(.005);continue
    last=b[:84];raw=bytearray(864*480*4)
    for y in range(480):raw[y*864*4:y*864*4+800*4]=b[y*800*4:(y+1)*800*4]
    number=int.from_bytes(b[:2],'big')
    before=time.monotonic_ns()
    for i,datagram in enumerate(pieces(bytes(raw),number)):
     sk.sendto(datagram,('127.0.0.1',ports['video']['port']))
     if i%24==23:time.sleep(.002)
    h=hashlib.sha256(b).hexdigest();video_log.append(dict(frame=number,monotonic_ns=before,backing_sha256=h))
    if len(video_log)%10==1:(run/f'posted-{len(video_log):04d}.bgra').write_bytes(b)
  except Exception as e:video_errors.append(repr(e))
  finally:sk.close()
 thread=threading.Thread(target=forward);thread.start()
 env=dict(os.environ,SUPRA_TEST_RPM_FILE=str(short/'rpm-source'),SUPRA_TEST_DUAL_RIC_PORT=str(ports['someip']['tcp']['30502']),SUPRA_CLUSTER_PRODUCER=str(producer),SUPRA_CLUSTER_DISPLAY_FILE=str(short/'cluster-display'),SUPRA_DUAL_HUD_FILE=str(short/'dashboard-mode'),SUPRA_DUAL_TEST_SINK_PORT=str(ports['someip']['tcp']['30503']),SUPRA_DUAL_TEST_SD_PORT=str(ports['someip']['sd_port']),SUPRA_DUAL_TEST_SCREEN_FILE=str(backing),SUPRA_V23_STYLE_FILE=str(short/'dashboard-style'),SUPRA_V23_COLOR_FILE=str(short/'tach-color'),SUPRA_V22_SHIFT_ENABLED_FILE=str(short/'shift-light-enabled'),SUPRA_V22_SHIFT_RPM_FILE=str(short/'shift-rpm'),SUPRA_V2_SHIFT_MODE_FILE=str(short/'shift-mode'),SUPRA_V24_DISPLAY_FILE=str(short/'display-profile'),SUPRA_MINIMAL_FILE=str(short/'minimal-display'),SUPRA_V2_BOOST_ERRORS=str(short/'boost-errors.jsonl'))
 for k in ('SUPRA_TEST_ISOLATED_PORTS','SUPRA_HUD_BROKER_SOCKET','SUPRA_HUD_HEARTBEAT','SUPRA_HUD_DISABLE_FILE'):env.pop(k,None)
 broker=None;broker_thread=None;broker_events=[];broker_errors=[]
 if a.continuous:
  assert 1<=a.duration<=180
  broker=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);broker.bind(str(short/'broker'));broker.listen(1);broker.settimeout(.1)
  env['SUPRA_HUD_BROKER_SOCKET']=str(short/'broker');env['SUPRA_HUD_HEARTBEAT']=str(short/'heartbeat')
  def broker_serve():
   try:
    while not stop.is_set():
     try:peer,_=broker.accept()
     except socket.timeout:continue
     with peer:
      peer.settimeout(1);request=exact(peer,14);assert request[:8]==b'ACQUIRE1';broker_events.append(dict(request_hex=request.hex(),at_ns=time.monotonic_ns()));peer.sendall(b'GO\n')
   except Exception as e:broker_errors.append(repr(e))
  broker_thread=threading.Thread(target=broker_serve);broker_thread.start()
  (short/'heartbeat').write_text(str(time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000)+'\n')
 command=[str((a.build/'worker').resolve()),'--continuous-v2-wide-combined' if a.continuous else '--parked-v2-wide-combined-candidate',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','0' if a.continuous else str(a.duration),str(short/(name+'.jsonl'))]
 (run/'command.json').write_text(json.dumps(dict(argv=command,fixtures='100ms factory-RPM and modeled diagnostic callbacks; explicit test-only monitor/admission. No live service.',environment={k:v for k,v in env.items() if k.startswith('SUPRA_')}),indent=2)+'\n')
 proc=None;source_log=[];handoff=None;resources=[];recording=[];next_record=0.
 def rpm_source():
  index=0
  while not stop.is_set():
   stamp=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000;step=index%98;value=(6600 if (index//5)%2 else 6300) if a.timing_source else 2000+100*(step if step<49 else 98-step)
   f=short/'rpm-source.new';f.write_text(f'{value} {stamp}\n');f.replace(short/'rpm-source');source_log.append(dict(index=index,value=value,at_ms=stamp));index+=1;stop.wait(.1)
 source_thread=threading.Thread(target=rpm_source);source_thread.start()
 while not (short/'rpm-source').exists():time.sleep(.001)
 try:
  with (run/'stdout.log').open('w') as stdout,(run/'stderr.log').open('w') as stderr:
   proc=subprocess.Popen(command,env=env,stdout=stdout,stderr=stderr);started=time.monotonic();taken=set();switched=set()
   while proc.poll() is None and time.monotonic()-started<a.duration+13:
    native_health()
    elapsed=time.monotonic()-started
    if a.record and elapsed>=next_record:
     label=name+'-record-%04d'%len(recording);hashes=capture(label);recording.append(dict(label=label,elapsed_seconds=elapsed,rgb_sha256=hashes));next_record=elapsed+.25
    if a.continuous:
     beat=short/'heartbeat.new';beat.write_text(str(time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000)+'\n');beat.replace(short/'heartbeat')
     if elapsed>=a.duration:proc.terminate();proc.wait(timeout=8);break
    if a.handoff_after and elapsed>=a.handoff_after and handoff is None:
     handoff_start=time.monotonic_ns();h=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);h.settimeout(3);h.connect(str(short/(name+'.jsonl.handoff')));h.sendall(b'YIELD1\n');answer=h.recv(128);h.close();handoff=dict(answer=answer.decode(),elapsed_ms=(time.monotonic_ns()-handoff_start)/1e6);assert answer==b'CLEAN\n',handoff
    if int(elapsed) not in {v['second'] for v in resources}:
     pids=[proc.pid];process_log=subprocess.check_output(['ps','-axo','pid=,ppid=,rss=,%cpu='],text=True)
     parsed=[line.split() for line in process_log.splitlines()];owned=[v for v in parsed if int(v[0])==proc.pid or int(v[1])==proc.pid]
     resources.append(dict(second=int(elapsed),processes=owned,rss_kib=sum(int(v[2]) for v in owned),cpu_percent=sum(float(v[3]) for v in owned)))
    if a.switch_layouts:
     for when,next_layout in ((4,1),(8,2)):
      if elapsed>=when and when not in switched:
       f=short/'cluster-display.new';f.write_text(f'SUPRA-CLUSTER-1\nmode=1\nlayout={next_layout}\nslots=0,4,8,1\n');f.chmod(0o600);f.replace(short/'cluster-display');switched.add(when)
    for second in sorted(set([5,9,12]+list(range(20,a.duration,10)))):
     if elapsed>=second and second not in taken:capture(name+f'-{second:02d}s');taken.add(second)
    time.sleep(.05)
   if proc.poll() is None:proc.terminate();proc.wait(timeout=8)
  clean=baseline();capture(name+'-final')
  rows=[json.loads(l) for l in (run/'stdout.log').read_text().splitlines() if l.startswith('{"reason"')];result=rows[-1] if rows else {}
  results.append(dict(name=name,returncode=proc.returncode,worker=result,complete_displays_restored=clean,video_posts=len(video_log),video_errors=video_errors,handoff=handoff,resources=resources,broker_events=broker_events,broker_errors=broker_errors,recording=recording))
  assert proc.returncode==(2 if a.expect_producer_failure else 0) and result.get('cleanup_verified') and clean and not video_errors and not broker_errors,results[-1]
  assert (len(video_log)>0)==bool(mode),results[-1]
  if a.expect_producer_failure:assert result.get('reason')=='cluster producer ended'
 finally:
  if proc and proc.poll() is None:proc.terminate();proc.wait(timeout=8)
  stop.set();thread.join(5);source_thread.join(5)
  if broker_thread:broker_thread.join(2);assert not broker_thread.is_alive();broker.close();(short/'broker').unlink()
  assert not thread.is_alive() and not source_thread.is_alive()
  (run/'simulated-rpm-source.json').write_text(json.dumps(source_log,indent=2)+'\n')
  (run/'forwarded-screen-posts.json').write_text(json.dumps(video_log,indent=2)+'\n')
  for f in short.glob(name+'.jsonl*'):
   if f.is_file():shutil.copyfile(f,run/f.name)
  (out/'results.json').write_text(json.dumps(dict(cases=results,scope=__doc__,inputs_unchanged=all(sha(Path(p))==h for p,h in identities.items())),indent=2)+'\n')
 print(name,results[-1],flush=True)
if a.title_reference:
 subprocess.run([sys.executable,str(Path(__file__).with_name('verify_capture_frames.py')),
  '--run',str(out),'--reference',str(a.title_reference.resolve()),'--baseline',str(a.baseline.resolve()),
  '--output',str(out/'native-title-verification.json')],check=True)
print('Completed transport/cleanup controls; native Screen and full-frame correspondence have separate evidence.')
