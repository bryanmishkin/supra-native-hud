from pathlib import Path
import os,sys,subprocess,time,json,socket,threading,shutil,signal
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--workspace',type=Path,required=True);ap.add_argument('--emulator-work',type=Path);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--sport',action='store_true');ap.add_argument('--manual-gear',action='store_true');ap.add_argument('--v22-settings',action='store_true');ap.add_argument('--combined',action='store_true');ap.add_argument('--settings-file-fixture',action='store_true');ap.add_argument('--expire-sport',action='store_true');ap.add_argument('--worker',type=Path,default=Path('outputs/v2-perf-worker-tests-2026-12-01/worker-final'));a=ap.parse_args()
if a.manual_gear:a.combined=True
if a.combined:a.sport=True
if a.expire_sport and not a.sport:ap.error('--expire-sport requires --sport')
root=a.workspace.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);work=a.emulator_work.resolve() if a.emulator_work else root/'outputs/hud-full-emulator-008'
source=Path(__file__).resolve().parent
import hashlib
image_names=('5ffc.bin','5ffb.bin','5ffe.bin','5ffd.bin','nor.bin','full.bin','k_image.bin')
(out/'emulator-location.json').write_text(json.dumps({'work':str(work)}))
(out/'firmware-before.json').write_text(json.dumps({str(p.relative_to(work/'supra-mid')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (work/'supra-mid').rglob('*') if p.name in image_names},indent=2))
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can,unpack_can
qemu=work/'tools/qemu-11.1.3/build-x86/qemu-system-arm'
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(qemu),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT='240',HMIEMU_DEV_BOARDLOG='0')
for k in ('HMIEMU_DEV_KPATCH','HMIEMU_DEV_GPATCH','HMIEMU_DEV_NAVI_BOTH','HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'):env.pop(k,None)

log=(out/'combined-boot-events.jsonl').open('w');err=(out/'combined-boot-stderr.log').open('w')
boot=subprocess.Popen([sys.executable,'-m','hmiemu','run','supra-mid','--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=log,stderr=err,start_new_session=True)
start=time.monotonic();stop=threading.Event();sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.bind(('127.0.0.1',0));sock.settimeout(.2);port=None;th=None;frames=[];results=[];errors=[];active=False;cleanup=False
controls=load_controls('supra-mid');todo,error=plan(controls,'ignition',['on']);assert not error
msgs=[(Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0) for m,v in todo]

def feed():
 while not stop.is_set():
  now=time.monotonic()
  for i,(m,ident,period,due) in enumerate(msgs):
   if now>=due:sock.sendto(pack_can(ident,m.next()),('127.0.0.1',port));msgs[i]=(m,ident,period,now+period)
  stop.wait(.01)
def shot(name):
 for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',out/f'{name}-{display}.png')
def client(label):
 p=out/label;p.mkdir(exist_ok=True);e=dict(env,HUD_REPLAY_EVIDENCE=str(p),HUD_WORKSPACE=str(root),HUD_EMULATOR_WORK=str(work),HUD_WORKER=str(a.worker.resolve()),HUD_WORKER_SPORT='1' if a.sport else '0',HUD_WORKER_COMBINED='1' if a.combined else '0',HUD_MANUAL_GEAR='1' if a.manual_gear else '0',HUD_V22_SETTINGS='1' if a.v22_settings else '0',HUD_SETTINGS_FILE_FIXTURE='1' if a.settings_file_fixture else '0',HUD_EXPIRE_SPORT='1' if a.expire_sport else '0')
 with (p/'client.log').open('w') as f:
  process=subprocess.Popen([sys.executable,str(source/'client.py')],env=e,stdout=f,stderr=f)
  cancelled=False;deadline=time.monotonic()+150
  try:
   while process.poll() is None:
    if time.monotonic()>deadline:raise TimeoutError('V2 client deadline')
    time.sleep(.1)
  finally:
   if process.poll() is None:
    process.send_signal(signal.SIGTERM)
    try:process.wait(timeout=25)
    except subprocess.TimeoutExpired:process.kill();process.wait();raise RuntimeError('Client cleanup did not finish')
  if cancelled:
   report=json.loads((p/'graphical-report.json').read_text())
   assert not report['cleanup_errors'] and (p/'graphical-cleared-hud.png').exists()
  else:assert process.returncode==0,(label,process.returncode)
 results.append(dict(client=label,exit=process.returncode,cancelled=cancelled,seconds=time.monotonic()-start))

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
 (out/'combined-report.json').write_text(json.dumps(dict(results=results,frames=frames,cleanup_ack=cleanup,errors=errors,scope='External loopback SOME/IP and ordinary ignition CAN. No debugger, diagnostic pattern, receiver code or internal state override. Actual host-built native V2 worker through a byte-preserving loopback relay; RPM, gear, sport readings, pressure sockets and monitor boundaries use explicit host test fixtures. 230x36 graphical rendering and cleanup.'),indent=2))
 (out/'observation-done').write_text('done')
 if 'observer' in globals():observer.wait(timeout=10)
 stop.set()
 if th:th.join(2)
 sock.close()
 if boot.poll() is None:boot.terminate()
 try:boot.wait(timeout=15)
 except subprocess.TimeoutExpired:os.killpg(boot.pid,signal.SIGKILL);boot.wait()
 log.close();err.close();(out/'combined-exit.json').write_text(json.dumps(dict(boot=boot.returncode,stopped_after_test=True)))
