from pathlib import Path
import os,sys,subprocess,time,json,socket,threading,shutil,signal
root=Path.cwd();out=Path(__file__).resolve().parent;work=root/'outputs/hud-full-emulator-008'
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can,unpack_can
qemu=work/'tools/qemu-11.1.3/build-x86/qemu-system-arm'
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(qemu),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT='480',HMIEMU_DEV_BOARDLOG='0')
for k in ('HMIEMU_DEV_KPATCH','HMIEMU_DEV_GPATCH','HMIEMU_DEV_NAVI_BOTH','HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'):env.pop(k,None)

log=(out/'combined-boot-events.jsonl').open('w');err=(out/'combined-boot-stderr.log').open('w')
boot=subprocess.Popen([sys.executable,'-m','hmiemu','run','supra-mid','--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=log,stderr=err,start_new_session=True)
start=time.monotonic();stop=threading.Event();sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.bind(('127.0.0.1',0));sock.settimeout(.2);port=None;th=None;frames=[];results=[];errors=[];active=False;cleanup=False
controls=load_controls('supra-mid');todo,error=plan(controls,'ignition',['on']);assert not error
for name,value in (('rpm','2500'),('speed','30')):
 more,error=plan(controls,name,[value]);assert not error;todo.extend(more)
(out/'can-inputs.json').write_text(json.dumps(dict(ignition='on',rpm=2500,engine_state=2,speed=30,scope='Cyclic external CAN from startup through cleanup; family RPM control marked unverified; no internal writes.'),indent=2))
msgs=[(Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0) for m,v in todo]
def send(data):sock.sendto(pack_can(0x6f1,data),('127.0.0.1',port));frames.append(dict(direction='tx',time=time.monotonic()-start,data=data.hex()))
def receive(deadline):
 while time.monotonic()<deadline:
  try:d,_=sock.recvfrom(64)
  except socket.timeout:continue
  f=unpack_can(d)
  if f and f[0]==0x660 and f[2][:1]==b'\xf1':
   frames.append(dict(direction='rx',time=time.monotonic()-start,data=f[2].hex()));return f[2][1:]
 raise TimeoutError('CAN diagnostic reply')
def exchange(req):
 assert req in [bytes.fromhex(x) for x in ('3102a102','3101a1025c000000','3101a1025d000000')]
 if len(req)<=6:send(bytes([0x60,len(req)])+req)
 else:
  send(bytes([0x60,0x10|(len(req)>>8),len(req)&255])+req[:5]);fc=receive(time.monotonic()+5);assert fc[0]==0x30,fc.hex()
  for i,o in enumerate(range(5,len(req),6)):send(bytes([0x60,0x21+i])+req[o:o+6]);time.sleep(.01)
 deadline=time.monotonic()+5
 while True:
  r=receive(deadline)
  if r[0]>>4!=0:raise RuntimeError('Unexpected transport response '+r.hex())
  payload=r[1:1+r[0]]
  if payload==b'\x7f\x31\x78':continue
  expected=b'\x71'+req[1:4];assert payload==expected,(req.hex(),payload.hex())
  results.append(dict(request=req.hex(),reply=payload.hex(),seconds=time.monotonic()-start));print(results[-1],flush=True);return

def feed():
 while not stop.is_set():
  now=time.monotonic()
  for i,(m,ident,period,due) in enumerate(msgs):
   if now>=due:sock.sendto(pack_can(ident,m.next()),('127.0.0.1',port));msgs[i]=(m,ident,period,now+period)
  stop.wait(.01)
def shot(name):
 for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',out/f'{name}-{display}.png')
def client(label):
 p=out/label;p.mkdir(exist_ok=True);e=dict(env,HUD_REPLAY_EVIDENCE=str(p),HUD_PICTURE_MODEL='7')
 with (p/'client.log').open('w') as f:r=subprocess.run([sys.executable,str(out/'client.py')],env=e,stdout=f,stderr=f,timeout=400)
 assert r.returncode==0,(label,r.returncode)
 results.append(dict(client=label,exit=r.returncode,seconds=time.monotonic()-start))
try:
 while time.monotonic()-start<15:
  pf=work/'supra-mid/run/ports.json'
  if pf.exists():
   info=json.loads(pf.read_text())
   if info['pid']==boot.pid:port=info['can'][0]['port'];break
  time.sleep(.1)
 assert port
 th=threading.Thread(target=feed,daemon=True);th.start()
 time.sleep(max(0,60-(time.monotonic()-start)))
 shot('baseline')
 client('normal')
 cleanup=True;time.sleep(8);shot('final-cleared')
finally:
 if active:
  try:exchange(bytes.fromhex('3102a102'));cleanup=True;time.sleep(3);shot('failure-cleared')
  except Exception as e:errors.append('STOP failed: '+repr(e))
 (out/'combined-report.json').write_text(json.dumps(dict(results=results,frames=frames,cleanup_ack=cleanup,errors=errors,scope='External loopback SOME/IP and ordinary ignition CAN. No debugger, diagnostic pattern, receiver code or internal state override. External sink selection with cyclic engine-running and speed inputs from boot, across passive and all captured CCP guidance contexts; full-area rendering remains the requirement.'),indent=2))
 (out/'observation-done').write_text('done')
 if 'observer' in globals():observer.wait(timeout=10)
 stop.set()
 if th:th.join(2)
 sock.close()
 if boot.poll() is None:boot.terminate()
 try:boot.wait(timeout=15)
 except subprocess.TimeoutExpired:os.killpg(boot.pid,signal.SIGKILL);boot.wait()
 log.close();err.close();(out/'combined-exit.json').write_text(json.dumps(dict(boot=boot.returncode,stopped_after_test=True)))
