"""Execute the host-built native worker against paired008 over a byte-preserving relay.
Only RPM acquisition and passive monitoring use existing SUPRA_TEST host fixtures.
The worker itself renders, encodes, swaps and cleans its images; no Python drawing.
"""
import os,sys,json,socket,struct,threading,subprocess,time,shutil,hashlib,tempfile
from pathlib import Path
root=Path(os.environ['HUD_WORKSPACE']);out=Path(os.environ['HUD_REPLAY_EVIDENCE']);runtime=Path(os.environ.get('HUD_EMULATOR_WORK',str(root/'outputs/hud-full-emulator-008')))/'supra-mid'
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.ports.someip_gate import ric_string
ports=json.loads((runtime/'run/ports.json').read_text());remote=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);remote.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);remote.settimeout(8)
def exact(s,n):
 b=b''
 while len(b)<n:
  more=s.recv(n-len(b))
  if not more:raise EOFError()
  b+=more
 return b
def packet(s):
 h=exact(s,16);n=struct.unpack_from('>I',h,4)[0];assert 8<=n<=65544
 return h+exact(s,n-8)
def init(method,body,seq):
 remote.sendall(struct.pack('>HHIHHBBBB',0xb006,method,8+len(body),0x5348,seq,1,1,0,0)+body)
 while True:
  p=packet(remote)
  if p[:2]==b'\xff\xff':continue
  assert p[14:16]==b'\x80\0';return p[16:]
assert init(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1),1)[:4]==struct.pack('>I',200)
assert init(4,struct.pack('>I',200),2)==b''
def snap(label):
 for display in ('hud','cluster'):shutil.copyfile(runtime/f'out/{display}.png',out/f'graphical-{label}-{display}.png')
# No invented fuel CAN mapping: wait for the observed normal factory display.
from PIL import Image
reference=Image.open(root/'outputs/v2-native-worker-emulator-pass-2026-12-01/normal/graphical-cleared-hud.png').convert('RGB').tobytes()
deadline=time.monotonic()+50;stable=0
while time.monotonic()<deadline:
 time.sleep(.5)
 current=Image.open(runtime/'out/hud.png').convert('RGB').tobytes()
 stable=stable+1 if current==reference else 0
 if stable>=6:break
assert stable>=6,'Normal factory baseline did not settle; no worker launched'
time.sleep(15)
assert Image.open(runtime/'out/hud.png').convert('RGB').tobytes()==reference
snap('baseline');transactions=[];cases=[];errors=[]
profile=root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin'
assert hashlib.sha256(profile.read_bytes()).hexdigest()=='f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791'
exe=Path(os.environ.get('HUD_WORKER',str(root/'outputs/v2-perf-worker-tests-2026-12-01/worker-final')))
sport=os.environ.get('HUD_WORKER_SPORT')=='1'
combined=os.environ.get('HUD_WORKER_COMBINED')=='1'
pressure=None
if combined:
 sys.path.insert(0,str(root/'work/supra-native-hud/tests'))
 from v2_integration import V2Servers
 if os.environ.get('HUD_MANUAL_GEAR')=='1':
  from v22_integration import V22Server
  pressure=V22Server('gears',out)
 else:pressure=V2Servers('positive',out/'unused-pressure-trigger')
 ps=socket.socket();ps.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);ps.bind(('127.0.0.1',6801));ps.listen();ps.settimeout(.1);pressure.sockets.append(ps)
 pt=threading.Thread(target=pressure.serve,args=(ps,pressure.rpm),daemon=True);pt.start();pressure.threads.append(pt)
temporary=tempfile.TemporaryDirectory(prefix='v2-worker-');short=Path(temporary.name)
for mode in ('steady','flash'):
 listener=socket.socket();listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',30502));listener.listen(1);listener.settimeout(5)
 def relay():
  try:
   client,_=listener.accept()
   with client:
    client.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);client.settimeout(8)
    while True:
     try:q=packet(client)
     except EOFError:return
     ident=len(transactions);(out/f'{mode}-worker-request-{ident:04d}.bin').write_bytes(q)
     start=time.monotonic();remote.sendall(q)
     while True:
      response=packet(remote);client.sendall(response)
      if response[:2]==b'\xff\xff':continue
      assert response[:4]==q[:4] and response[8:12]==q[8:12]
      (out/f'{mode}-worker-response-{ident:04d}.bin').write_bytes(response)
      transactions.append(dict(mode=mode,method=int.from_bytes(q[2:4],'big'),ms=(time.monotonic()-start)*1000,return_code=response[15]));break
  except Exception as e:errors.append(repr(e))
 th=threading.Thread(target=relay,daemon=True);th.start()
 env=dict(os.environ,SUPRA_V2_SHIFT_MODE=mode)
 if os.environ.get('HUD_SETTINGS_FILE_FIXTURE')=='1':
  settings=short/(mode+'-shift-mode');settings.write_text(mode+'\n');env['SUPRA_V2_SHIFT_MODE_FILE']=str(settings)
  env['SUPRA_V2_SHIFT_MODE']='flash' if mode=='steady' else 'steady' # prove file takes precedence
  shutil.copyfile(settings,out/settings.name)
 settings_changes=[];setting_stage=0
 if os.environ.get('HUD_V22_SETTINGS')=='1':
  rpm_setting=short/(mode+'-shift-rpm');enable_setting=short/(mode+'-shift-enabled')
  rpm_setting.write_text('7000\n');enable_setting.write_text('on\n')
  env['SUPRA_V22_SHIFT_RPM_FILE']=str(rpm_setting);env['SUPRA_V22_SHIFT_ENABLED_FILE']=str(enable_setting)
 if os.environ.get('HUD_EXPIRE_SPORT')=='1':env['SUPRA_TEST_SPORT_STALE']='1'
 else:env.pop('SUPRA_TEST_SPORT_STALE',None)
 if pressure and os.environ.get('HUD_MANUAL_GEAR')=='1':pressure.begin=time.monotonic()
 proc=subprocess.Popen([str(exe),'--parked-v2-wide-combined-candidate' if combined else '--parked-v2-wide-sport-candidate' if sport else '--parked-v2-wide-guidance-stopped',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','5',str(short/(mode+'.jsonl'))],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  start=time.monotonic();i=0
  while proc.poll() is None and time.monotonic()-start<12:
   elapsed=time.monotonic()-start
   if os.environ.get('HUD_V22_SETTINGS')=='1' and setting_stage<4 and elapsed>=setting_stage+1:
    path,value=[(rpm_setting,'6500\n'),(enable_setting,'off\n'),(enable_setting,'on\n'),(rpm_setting,'6600\n')][setting_stage]
    temp=short/'setting-new';temp.write_text(value);temp.replace(path);settings_changes.append(dict(seconds=elapsed,file=path.name,value=value));setting_stage+=1
   time.sleep(.1);snap(f'{mode}-{i:03d}');i+=1
  stdout,stderr=proc.communicate(timeout=3)
  (out/(mode+'-stdout.json')).write_text(stdout);(out/(mode+'-stderr.txt')).write_text(stderr)
  report=json.loads(stdout);assert proc.returncode==0 and report['cleanup_verified'],(report,stderr)
  cases.append(dict(mode=mode,worker=report,settings_changes=settings_changes))
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=5)
  th.join(5);listener.close()
  journal=short/(mode+'.jsonl')
  if journal.exists():shutil.copyfile(journal,out/journal.name)
  if combined:
   pj=Path(str(journal)+'.pressure.jsonl')
   if pj.exists():shutil.copyfile(pj,out/pj.name)
 time.sleep(15);snap(mode+'-cleared')
time.sleep(15);snap('cleared');remote.close()
(out/'graphical-report.json').write_text(json.dumps(dict(transactions=transactions,cases=cases,cleanup_errors=errors,worker_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),sport=sport,combined=combined,settings_file_fixture=os.environ.get('HUD_SETTINGS_FILE_FIXTURE')=='1',pressure_requests=getattr(pressure,'pressures',len(getattr(pressure,'order',[]))) if pressure else 0,manual_gear=os.environ.get('HUD_MANUAL_GEAR')=='1',v22_settings=os.environ.get('HUD_V22_SETTINGS')=='1',expire_sport=os.environ.get('HUD_EXPIRE_SPORT')=='1',scope='Actual host-built C++ worker with synthetic telemetry fixtures and test monitor; sport fixtures enter the production property parser/readout aggregator. Byte-preserving external loopback relay into unchanged paired008. No vehicle or actual DSI acquisition.'),indent=2))
if pressure:
 pressure.close();assert not pressure.errors,pressure.errors
temporary.cleanup()
assert not errors,errors
