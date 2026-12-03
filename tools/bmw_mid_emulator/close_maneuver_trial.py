from pathlib import Path
import os,sys,json,time,socket,struct,subprocess,threading,re,select,shutil,hashlib
root=Path.cwd(); out=root/'outputs/v3-bmw-mid-paired-2026-12-03'; work=out/'work'; fam=work/'g30-mid'; sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can
from hmiemu.ports.display_sink import DisplaySink
from hmiemu.ports.someip_gate import ric_string
from hmiemu.ports.pip_picture import frame
from PIL import Image,ImageDraw
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from run_corrected_pip_trial import plan as pip_plan
from pip_trial import descriptor,steps as pip_steps,withdrawal
source=root/'work/g30-pip-reference/milestone-7/src/cluster/guidance/graph_template.hpp'; text=source.read_text()
arrays={n:bytes(map(int,re.findall(r'\d+',v))) for n,v in re.findall(r'static const uint8_t (\w+)\[\] = \{([^}]+)\}',text)}
def steps(name):
 block=re.search(r'static const Frame '+name+r'\[\] = \{(.*?)\};',text,re.S)[1]
 return [(int(m,16),arrays[n]) for m,n in re.findall(r'\{ (0x\w+), (\w+), \d+ \}',block)]
art=[]
for i,c in enumerate(('red','blue')):
 im=Image.new('RGBA',(277,160),c);ImageDraw.Draw(im).text((10,60),'V3 MID '+str(i),fill='white');art.append(im)
(out/'video.raw').write_bytes(frame(art[0],1,0))
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'),MINIDIG_CAPTURE=str(out/'video.raw'),MINIDIG_CAPLIVE='1')
for k in list(env):
 if k.startswith('HMIEMU_DEV_'):env.pop(k)
log=(out/'video-run.jsonl').open('w');boot=subprocess.Popen([sys.executable,'-m','hmiemu','run','g30-mid','--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=log,stderr=log)
stop=threading.Event();rows=[];events=[];errors=[];sock=None;sink=None;cancelled=False
try:
 for _ in range(100):
  try:
   ports=json.loads((fam/'run/ports.json').read_text())
   if ports['pid']==boot.pid:break
  except (OSError,ValueError):pass
  time.sleep(.1)
 else:raise RuntimeError('no own ports')
 controls=load_controls('g30-mid');msgs=[]
 for name,arg in [('ignition','on'),('rpm','3000'),('speed','40')]:
  todo,err=plan(controls,name,[arg]);assert not err
  for m,v in todo:msgs.append([Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0])
 def feed():
  udp=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
  while not stop.wait(.005):
   now=time.monotonic()
   for m in msgs:
    if now>=m[3]:udp.sendto(pack_can(m[1],m[0].next()),('127.0.0.1',ports['can'][0]['port']));m[3]=now+m[2]
  udp.close()
 th=threading.Thread(target=feed);th.start();time.sleep(45)
 def shot(label):
  for d in ('hud','cluster'):
   p=fam/'out'/f'{d}.png'
   if p.exists():shutil.copyfile(p,out/f'{label}-{d}.png')
 shot('baseline');sink=DisplaySink(ports['someip']['sd_port'],ports['someip']['tcp']['30503'])
 sock=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sock.settimeout(8);seq=0
 def read(n):
  b=b''
  while len(b)<n:
   x=sock.recv(n-len(b))
   if not x:raise EOFError()
   b+=x
  return b
 def call(m,b):
  global seq
  seq+=1;sock.sendall(struct.pack('>HHIHHBBBB',0xb006,m,len(b)+8,0x5348,seq,1,1,0,0)+b)
  while True:
   h=read(16);length=struct.unpack_from('>I',h,4)[0];assert 8<=length<=65544;r=read(length-8)
   if struct.unpack_from('>H',h,10)[0]!=seq:continue
   rows.append(dict(method=m,session=seq,rc=h[15],response=r.hex()));assert h[15]==0,rows[-1];return r
 def poll(seconds):
  end=time.monotonic()+seconds;k=0
  while time.monotonic()<end:
   now=time.monotonic();sink.tick(now)
   for sk in select.select(sink.sockets(),[],[],.05)[0]:events.extend(sink.on_readable(sk,now))
   k+=1;tmp=out/'video.next';tmp.write_bytes(frame(art[(k//10)%2],k+1,1));tmp.replace(out/'video.raw')
 response=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1))
 packet=struct.pack('>HHIHHBBBB',0xb006,1,len(response)+8,0x5348,1,1,1,128,0)+response
 a=pip_plan(packet,(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin').read_bytes(),'day',69)
 call(4,struct.pack('>I',200));poll(3)
 check=struct.pack('>II',200,a['resource_id'])+b'\2';call(2,check);call(3,descriptor(a))
 for method,b in pip_steps(a):call(method,b)
 poll(12);shot('active-a');poll(8);shot('active-b')
 for method,b in withdrawal(a):call(method,b)
 call(8,struct.pack('>II',200,a['resource_id']));call(2,check);cancelled=True;poll(3);shot('cleared')
except Exception as e:errors.append(repr(e))
finally:
 stop.set()
 if 'th' in globals():th.join(2)
 if sock:sock.close()
 if sink:sink.close()
 boot.terminate()
 try:boot.wait(timeout=15)
 except subprocess.TimeoutExpired:boot.kill();boot.wait()
 log.close();(out/'video-result.json').write_text(json.dumps(dict(transactions=rows,sink_events=events,errors=errors,cleanup_ack=cancelled,exit=boot.returncode,template_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),scope='Exact BMW Mid paired firmware; file-backed modeled CSI input, not proof of head-unit Ethernet video delivery. No debugger. Existing two kernel hardware-compatibility patches from upstream emulator recipe.'),indent=2));print(json.dumps(dict(calls=len(rows),events=events,errors=errors,cleanup=cancelled)))
