from pathlib import Path
import sys,json,socket,struct,hashlib,time
root=Path.cwd();work=root/'outputs/hud-full-emulator-008';evidence=Path(__file__).resolve().parent/'normal';evidence.mkdir(exist_ok=True)
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.ports.someip_gate import ric_string
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra
ports=json.loads((work/'supra-mid/run/ports.json').read_text());sock=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sock.settimeout(8)
rows=[];seq=0;passive=False;cases=[]

def read(n):
 b=b''
 while len(b)<n:
  r=sock.recv(n-len(b))
  if not r:raise RuntimeError('connection closed')
  b+=r
 return b

def call(method,body):
 global seq
 if passive and method in (9,10) and len(body)>22:
  b=bytearray(body)
  if method==10 and b[8]==15:b[22]=1
  if method==9 and b[8]==33:
   assert len(b)==59
   active=struct.unpack_from('>I',b,22)[0]
   struct.pack_into('>II',b,22,0xffffffff,active)
  body=bytes(b)
 seq+=1;q=struct.pack('>HHIHHBBBB',0xb006,method,8+len(body),0x5348,seq,1,1,0,0)+body
 (evidence/f'sink-watch-video-wire-{seq:02d}-request.bin').write_bytes(q);sock.sendall(q)
 for _ in range(12):
  h=read(16);svc,meth,length,client,session,proto,interface,kind,rc=struct.unpack('>HHIHHBBBB',h)
  assert 8<=length<=65544
  b=read(length-8)
  if svc==0xffff:continue
  if session!=seq:continue
  assert (svc,meth,client,kind,rc)==(0xb006,method,0x5348,128,0),(svc,meth,client,kind,rc)
  (evidence/f'sink-watch-video-wire-{seq:02d}-response.bin').write_bytes(h+b)
  rows.append({'method':method,'session':seq,'body_bytes':len(body),'response':b.hex(),'sha256':hashlib.sha256(body).hexdigest()});print(rows[-1],flush=True);return b
 raise RuntimeError('response mismatch')
from hmiemu.ports.display_sink import DisplaySink, subscribe_message
from hmiemu.ports.pip_picture import frame,pieces
from run_corrected_pip_trial import plan
from pip_trial import descriptor,steps,withdrawal,state
from PIL import Image
import select,shutil
# Load assets before changing any receiver resource.
im=Image.open(root/'outputs/hud-008-resource-selection-2026-11-30/image-focused-bundle/perf/perf-0.png').convert('RGBA').resize((277,160))
profile=(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin').read_bytes()
sink=DisplaySink(ports['someip']['sd_port'],ports['someip']['tcp']['30503'])
video=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);events=[];selection=None;attempted=False;graph=False;a=None;frame_no=0;performance_frames=0;cleanup_frames=0;unsubscribe_sent=False

def poll(duration,paint=False,renew=True):
 global selection,frame_no,performance_frames
 end=time.monotonic()+duration;last=0
 while time.monotonic()<end:
  now=time.monotonic()
  if renew:sink.tick(now)
  for sk in select.select(sink.sockets(),[],[],.05)[0]:
   for ev in sink.on_readable(sk,now):
    events.append(ev);print('sink',ev,flush=True)
    if ev[0]=='request':selection=ev[1:]
  if paint and selection and selection[0]==0 and now-last>=.25:
   sel,width,height,scale=selection
   if (sel,width,height)!=(0,277,160):raise RuntimeError('Not the expected windshield request: '+str(selection))
   frame_no+=1;performance_frames+=1
   raw=frame(im,frame_no,sel)
   for datagram in pieces(raw,frame_no):video.sendto(datagram,('127.0.0.1',ports['video']['port']))
   last=now
wire=json.loads((Path(__file__).resolve().parent/'producer-wire.json').read_text());assert wire['commit']=='84db9f8146d74e2da2f3a016699da65b4b9af92e'
resources={struct.unpack_from('>I',bytes.fromhex(row['body']),4)[0]:bytes.fromhex(row['body'])[8] for row in wire['frames'] if row['method']==3}
attempted_resources=[];errors=[]
def shot(label):
 for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',evidence/f'{label}-{display}.png')
variants=json.loads((root/'outputs/hud-startup-replay-2026-11-30/ccp-capture-roundtrips.json').read_text())['cases']
ccp=struct.pack('>IIBII',200,0x11000000,17,58,1)+bytes.fromhex(variants[0]['wire'])
try:
 result=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1))
 assert result[:4]==struct.pack('>I',200)
 assert call(9,ccp)==b'';assert call(4,struct.pack('>I',200))==b''
 for rid,kind in resources.items():assert call(2,struct.pack('>IIB',200,rid,kind))==b'\0'
 poll(5);shot('baseline');graph=True
 for index,row in enumerate(wire['frames']):
  method=row['method'];body=bytes.fromhex(row['body'])
  assert body[:4]==struct.pack('>I',200)
  if method==3:attempted_resources.append((struct.unpack_from('>I',body,4)[0],body[8]))
  reply=call(method,body)
  assert reply in (b'\0',b'\1') if method==2 else reply==b''
  first=len(events);before=performance_frames
  held=method==4 or (method==9 and len(body)>8 and body[8]==33)
  poll(3 if held else .05,True)
  if held:
   label=f'upstream-step-{index:03d}-method-{method}'
   shot(label);cases.append(dict(label=label,step=index,method=method,selection=selection,events=events[first:],performance_frames=performance_frames-before));print('CASE',cases[-1],flush=True)
 poll(8,True);shot('upstream-final')
finally:
 try:
  if graph:
   for row in wire['cancel']:
    try:assert call(row['method'],bytes.fromhex(row['body']))==b''
    except Exception as e:errors.append('withdraw: '+repr(e))
   try:assert call(9,ccp)==b'';assert call(4,struct.pack('>I',200))==b''
   except Exception as e:errors.append('checkpoint: '+repr(e))
  if selection and selection[0]==0 and performance_frames:
   frame_no+=1;cleanup_frames+=1
   raw=frame(Image.new('RGBA',(277,160)),frame_no,selection[0])
   for datagram in pieces(raw,frame_no):video.sendto(datagram,('127.0.0.1',ports['video']['port']))
  for rid,kind in sorted(set(attempted_resources)):
   try:assert call(8,struct.pack('>II',200,rid))==b'';assert call(2,struct.pack('>IIB',200,rid,kind))==b'\0'
   except Exception as e:errors.append('resource: '+repr(e))
  if sink.tcp:
   msg=bytearray(subscribe_message(sink.tcp.getsockname()[1],sink._next()));msg[33:36]=bytes(3);sink._sd_send(bytes(msg));unsubscribe_sent=True
  sink.close();time.sleep(10)
  for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',evidence/f'sink-watch-video-cleared-{display}.png')
 finally:
  sink.close();video.close();sock.close()
  (evidence/'sink-watch-video-report.json').write_text(json.dumps(dict(transactions=rows,cases=cases,sink_events=events,selection=selection,performance_frames=performance_frames,cleanup_frames=cleanup_frames,unsubscribe_sent=unsubscribe_sent,cleanup_errors=errors,source_commit=wire['commit'],owned_resources=sorted(set(attempted_resources)),limits='Actual upstream host-generated guidance setup sent over loopback; existing receiver session established separately; checkpoint CCP0 restored and captured cancellation emitted. No QNX player execution or car proof.',car_ready=False),indent=2))
assert not errors,errors
