#!/usr/bin/env python3
"""Copy the pinned prepared lab and run a bounded, loopback-only emulator.

Create LAB/stop-request to stop this runner and its owned emulator cleanly.
No debugger is enabled. Existing prepared kernel/peripheral accommodations
are preserved, while the receiver graphics application remains unchanged.
"""
import argparse,hashlib,json,os,signal,socket,subprocess,sys,time,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--prepared',type=Path,required=True);p.add_argument('--hmiemu',type=Path,required=True);p.add_argument('--qemu',type=Path,required=True);p.add_argument('--lab',type=Path,required=True);p.add_argument('--seconds',type=int,default=300);a=p.parse_args()
assert 60<=a.seconds<=900
expected=json.loads(Path(__file__).with_name('runtime-hashes.json').read_text())
a.lab=a.lab.resolve();a.lab.mkdir(parents=True,exist_ok=False);dest=a.lab/'supra-mid';dest.mkdir();receipts=[]
for name,digest in expected.items():
 src=a.prepared/name;data=src.read_bytes();assert hashlib.sha256(data).hexdigest()==digest, 'wrong prepared input: '+name
 shutil.copy2(src,dest/name);receipts.append(dict(name=name,sha256=digest))
revision=subprocess.check_output(['git','-C',str(a.hmiemu),'rev-parse','HEAD'],text=True).strip();assert revision=='4323d0bd9c0cc57b5239618a5ed2f24f325939c6'
(a.lab/'hmiemu-diff.patch').write_bytes(subprocess.check_output(['git','-C',str(a.hmiemu),'diff']))
(a.lab/'identity.json').write_text(json.dumps(dict(inputs=receipts,hmiemu_revision=revision,qemu_sha256=hashlib.sha256(a.qemu.read_bytes()).hexdigest(),python=sys.version,scope='Original graphics application, existing prepared peripheral/kernel accommodations; synthetic ignition and speed; ordinary external graphics inputs; no debugger or application code changes'),indent=2))
sys.path.insert(0,str(a.hmiemu.resolve()))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can
controls=load_controls('supra-mid');todo,error=plan(controls,'ignition',['on']);assert not error
extra,error=plan(controls,'speed',['80']);assert not error;todo+=extra
messages=[(Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0) for m,v in todo]
env={k:v for k,v in os.environ.items() if not k.startswith('HMIEMU_DEV_')}
env.update(PYTHONPATH=str(a.hmiemu.resolve()),HMIEMU_QEMU=str(a.qemu.resolve()),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT=str(a.seconds),HMIEMU_DEV_BOARDLOG='0')
log=(a.lab/'boot-events.jsonl').open('w');err=(a.lab/'boot-stderr.log').open('w')
child=subprocess.Popen([sys.executable,'-m','hmiemu','run','supra-mid','--work',str(a.lab),'--json'],env=env,stdin=subprocess.PIPE,stdout=log,stderr=err,start_new_session=True)
(a.lab/'owned-processes.json').write_text(json.dumps(dict(runner=os.getpid(),hmiemu=child.pid)))
sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);start=time.monotonic();port=None
try:
 while child.poll() is None and time.monotonic()-start<a.seconds+15:
  if (a.lab/'stop-request').exists():break
  pf=dest/'run/ports.json'
  if port is None and pf.exists():
   info=json.loads(pf.read_text())
   if info['pid']==child.pid:port=info['can'][0]['port'];print('Local emulator ready; allow initialization before replay',flush=True)
  now=time.monotonic()
  if port:
   for i,(message,ident,period,due) in enumerate(messages):
    if ident==0x1a1 and now-start<60:continue
    if now>=due:sock.sendto(pack_can(ident,message.next()),('127.0.0.1',port));messages[i]=(message,ident,period,now+period)
  time.sleep(.01)
finally:
 if child.poll() is None:child.terminate()
 try:child.wait(timeout=15)
 except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
 sock.close();log.close();err.close()
 checks={name:hashlib.sha256((a.prepared/name).read_bytes()).hexdigest()==digest for name,digest in expected.items()}
 (a.lab/'exit.json').write_text(json.dumps(dict(returncode=child.returncode,originals_unchanged=checks),indent=2))
 assert all(checks.values())
