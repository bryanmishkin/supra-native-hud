from pathlib import Path
import os,sys,subprocess,time,json,socket,threading,shutil,signal
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True);ap.add_argument('--experiment',type=Path,required=True);a=ap.parse_args()
root=a.workspace.resolve();experiment=a.experiment.resolve();
source=experiment/'source'
if source.exists():sys.path.insert(0,str(source))
(experiment/'environment.json').write_text(json.dumps({k:v for k,v in os.environ.items() if k.startswith(('NAMED_RUNTIME_','STOCK_SWAP_')) or k=='TESTBMP_SETTLE_SECONDS'},indent=2)+'\n')
out=experiment/'scene';out.mkdir(exist_ok=False);work=experiment/'work'
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can,unpack_can
qemu=root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(qemu),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT='400',HMIEMU_DEV_BOARDLOG='0')
for k in ('HMIEMU_DEV_KPATCH','HMIEMU_DEV_GPATCH','HMIEMU_DEV_NAVI_BOTH','HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'):env.pop(k,None)
assert not any(k in env for k in ('HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'))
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
def exchange(req):
 assert req in allowed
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
  expected=expected_replies[req];assert payload==expected,(req.hex(),payload.hex())
  results.append(dict(request=req.hex(),reply=payload.hex(),seconds=time.monotonic()-start));print(results[-1],flush=True);return payload

def feed():
 while not stop.is_set():
  now=time.monotonic()
  for i,(m,ident,period,due) in enumerate(msgs):
   if now>=due:sock.sendto(pack_can(ident,m.next()),('127.0.0.1',port));msgs[i]=(m,ident,period,now+period)
  stop.wait(.01)
def shot(name):
 for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',out/f'{name}-{display}.png')
cases=[('custom-a',bytes.fromhex('3101a1025c000000')),('custom-b',bytes.fromhex('3101a1025d000000')),('custom-a-return',bytes.fromhex('3101a1025c000000'))]
allowed={r for _,r in cases}|{bytes.fromhex('3102a102')}
expected_replies={r:b'\x71'+r[1:4] for _,r in cases}
expected_replies[bytes.fromhex('3102a102')]=bytes.fromhex('7102a102')
try:
 while time.monotonic()-start<15:
  pf=work/'supra-mid/run/ports.json'
  if pf.exists():
   info=json.loads(pf.read_text())
   if info['pid']==boot.pid:port=info['can'][0]['port'];break
  time.sleep(.1)
 assert port
 th=threading.Thread(target=feed,daemon=True);th.start()
 launches=[]
 launch_deadline=time.monotonic()+10
 while time.monotonic()<launch_deadline:
  launches=[]
  for line in subprocess.check_output(['ps','-axo','pid,args'],text=True).splitlines():
   fields=line.strip().split(None,1)
   if len(fields)==2 and fields[1].startswith(str(qemu)+' ') and str(experiment) in fields[1]:launches.append({'pid':int(fields[0]),'command':fields[1]})
  if len(launches)==2:break
  time.sleep(.2)
 assert len(launches)==2
 assert all(' -gdb ' not in x['command'] and ' -S ' not in x['command'] and ' -s ' not in x['command'] for x in launches)
 (experiment/'qemu-launch-proof.json').write_text(json.dumps(launches,indent=2)+'\n')
 time.sleep(max(0,float(os.environ.get("TESTBMP_SETTLE_SECONDS","80"))-(time.monotonic()-start)))
 exchange(bytes.fromhex('3102a102'));time.sleep(4);shot('baseline')
 sys.path.insert(0,str(source if source.exists() else Path(__file__).parent))
 from external_sequence import exercise
 active=True
 exercise(locals())
 exchange(bytes.fromhex('3102a102'));active=False;time.sleep(4);shot('final-cleared');cleanup=True

except BaseException as e:
 errors.append('Experiment failed: '+repr(e))
 raise
finally:
 if active:
  try:exchange(bytes.fromhex('3102a102'));cleanup=True;time.sleep(3);shot('failure-cleared')
  except Exception as e:errors.append('STOP failed: '+repr(e))
 (out/'combined-report.json').write_text(json.dumps(dict(results=results,frames=frames,cleanup_ack=cleanup,errors=errors,scope='Unchanged isolated images, external commands only; no debugger endpoint or directed native calls. No physical car access.'),indent=2))
 stop.set()
 if th:th.join(2)
 sock.close()
 if boot.poll() is None:boot.terminate()
 try:boot.wait(timeout=15)
 except subprocess.TimeoutExpired:os.killpg(boot.pid,signal.SIGKILL);boot.wait()
 log.close();err.close();(out/'combined-exit.json').write_text(json.dumps(dict(boot=boot.returncode,stopped_after_test=True)))
