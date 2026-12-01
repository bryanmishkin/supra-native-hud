from pathlib import Path
import os,sys,subprocess,time,json,socket,threading,shutil,signal
root=Path.cwd();out=Path(__file__).resolve().parent;work=out/'work'
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can,unpack_can
qemu=root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(qemu),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT='180',HMIEMU_DEV_BOARDLOG='0')
for k in ('HMIEMU_DEV_KPATCH','HMIEMU_DEV_GPATCH','HMIEMU_DEV_NAVI_BOTH','HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'):env.pop(k,None)

log=(out/'combined-boot-events.jsonl').open('w');err=(out/'combined-boot-stderr.log').open('w')
boot=subprocess.Popen([sys.executable,'-m','hmiemu','run','supra-mid','--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=log,stderr=err,start_new_session=True)
start=time.monotonic();stop=threading.Event();sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.bind(('127.0.0.1',0));sock.settimeout(.2);port=None;th=None;frames=[];results=[];errors=[];active=False;cleanup=False
controls=load_controls('supra-mid');todo,error=plan(controls,'ignition',['on']);assert not error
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
def transaction(req):
 assert req[:1] in (b'\x22',b'\x2e',b'\x10')
 if req[0]==0x22:assert req[1:] in (b'\x30\x00',b'\x30\x01')
 if req[0]==0x2e:assert req[1:3]==b'\x30\x00' and len(req)==147
 if req[0]==0x10:assert req in (b'\x10\x03',b'\x10\x01')
 if len(req)<=6:send(bytes([0x60,len(req)])+req)
 else:
  send(bytes([0x60,0x10|(len(req)>>8),len(req)&255])+req[:5]);fc=receive(time.monotonic()+8);assert fc[0]==0x30,fc.hex()
  block,delay=fc[1],fc[2];delay=delay/1000 if delay<=127 else .001
  for i,offset in enumerate(range(5,len(req),6)):
   send(bytes([0x60,0x20|((i+1)&15)])+req[offset:offset+6]);time.sleep(max(.001,delay))
   if block and (i+1)%block==0 and offset+6<len(req):
    fc=receive(time.monotonic()+8);assert fc[0]==0x30
 deadline=time.monotonic()+8
 while True:
  r=receive(deadline)
  if r[0]>>4==0:
   payload=r[1:1+r[0]]
   if payload==bytes([0x7f,req[0],0x78]):continue
   break
  assert r[0]>>4==1,r.hex()
  total=((r[0]&15)<<8)|r[1];assert 0<total<=4095
  payload=bytearray(r[2:]);send(bytes([0x60,0x30,0,0]));seq=1
  while len(payload)<total:
   c=receive(deadline);assert c[0]==0x20|(seq&15),c.hex();seq+=1;payload.extend(c[1:])
  payload=bytes(payload[:total]);break
 results.append(dict(request=req.hex(),reply=payload.hex()));print(dict(request=req[:3].hex(),reply_prefix=payload[:12].hex()),flush=True);return payload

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
 with (p/'client.log').open('w') as f:r=subprocess.run([sys.executable,str(out/'client.py')],env=e,stdout=f,stderr=f,timeout=180)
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


 original=transaction(bytes.fromhex('223000'));assert original[:3]==bytes.fromhex('623000') and len(original)==147
 (out/'coding3000-original.bin').write_bytes(original[3:])
 session=transaction(bytes.fromhex('1003'))
 if session[:2]==bytes.fromhex('5003'):
  try:
   answer=transaction(bytes.fromhex('2e3000')+original[3:])
   assert transaction(bytes.fromhex('223000'))==original
  finally:
   back=transaction(bytes.fromhex('1001'));assert back[:2]==bytes.fromhex('5001')
 else:assert transaction(bytes.fromhex('223000'))==original

 cleanup=True;time.sleep(8);shot('final-cleared')
finally:
 if active:
  try:exchange(bytes.fromhex('3102a102'));cleanup=True;time.sleep(3);shot('failure-cleared')
  except Exception as e:errors.append('STOP failed: '+repr(e))
 (out/'combined-report.json').write_text(json.dumps(dict(results=results,frames=frames,cleanup_ack=cleanup,errors=errors,scope='External loopback SOME/IP and ordinary ignition CAN. No debugger, diagnostic pattern, receiver code or internal state override. Disposable cloned emulator state only. Explicit extended diagnostic session followed by identical-data coding write and default-session return; no firmware binary edits, security-access attempt or vehicle contact. Original coding restored/read back if writes admitted.'),indent=2))
 (out/'observation-done').write_text('done')
 if 'observer' in globals():observer.wait(timeout=10)
 stop.set()
 if th:th.join(2)
 sock.close()
 if boot.poll() is None:boot.terminate()
 try:boot.wait(timeout=15)
 except subprocess.TimeoutExpired:os.killpg(boot.pid,signal.SIGKILL);boot.wait()
 log.close();err.close();(out/'combined-exit.json').write_text(json.dumps(dict(boot=boot.returncode,stopped_after_test=True)))
