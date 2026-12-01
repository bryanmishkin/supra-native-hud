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
import select,shutil,threading
from hmiemu.probe import load_controls,Message,plan as can_plan
from hmiemu.ports.endpoints import pack_can
controls=load_controls("supra-mid")
can_socket=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
can_stop=threading.Event(); can_lock=threading.Lock(); bus_messages=[]; bus_events=[]; can_counts={}
def bus(engine,rpm,speed):
 global bus_messages
 entries=[]
 for signal,value in (("rpm",rpm),("speed",speed)):
  items,error=can_plan(controls,signal,[str(value)]);assert not error
  for spec,values in items:
   if signal=="rpm":values["engine_state"]=engine
   entries.append([Message(controls,spec,values),int(spec["id"],16),spec.get("cycle_ms",100)/1000,0])
 with can_lock:bus_messages=entries
 bus_events.append(dict(time=time.monotonic(),engine_state=engine,rpm=rpm,speed=speed,first_frames=[dict(id=hex(x[1]),data=x[0].next().hex()) for x in entries]))
def feed_bus():
 while not can_stop.is_set():
  with can_lock:
   now=time.monotonic()
   for entry in bus_messages:
    if now>=entry[3]:
     can_socket.sendto(pack_can(entry[1],entry[0].next()),("127.0.0.1",ports["can"][0]["port"]));entry[3]=now+entry[2];can_counts[str(entry[1])]=can_counts.get(str(entry[1]),0)+1
  can_stop.wait(.005)
bus(0,0,0);bus_thread=threading.Thread(target=feed_bus,daemon=True);bus_thread.start()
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
try:
 result=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1))
 a=plan((evidence/'sink-watch-video-wire-01-response.bin').read_bytes(),profile,'day',69)
 call(4,struct.pack('>I',200));check=struct.pack('>II',200,a['resource_id'])
 assert call(2,check+b'\x02')==b'\0'
 attempted=True;assert call(3,descriptor(a))==b''
 assert call(2,check+b'\x02')==b'\1'
 variants=json.loads((root/'outputs/hud-startup-replay-2026-11-30/ccp-capture-roundtrips.json').read_text())['cases']
 def ccp(case):
  payload=bytes.fromhex(variants[case]['wire']);assert len(payload)==58
  return struct.pack('>IIBII',200,0x11000000,17,58,1)+payload
 def shot(label):
  for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',evidence/f'{label}-{display}.png')
 from b006_distance import replace_distance
 poll(3);shot('baseline')
 graph=True
 for method,body in steps(a):assert call(method,body)==b''
 description=next(body for method,body in steps(a) if method==10 and body[8]==15)
 method,template=a['support_start'][1];assert method==10
 for engine,rpm,speed in ((0,0,0),(2,800,0),(2,2500,30),(2,3500,100)):
  bus(engine,rpm,speed);poll(5,True)
  for distance in (484,69):
   assert call(9,ccp(0))==b''
   assert call(10,replace_distance(bytes.fromhex(template),distance))==b''
   assert call(10,description)==b''
   for guidance_state in (2,4,7,8):
    assert call(9,state(a,guidance_state,a['models'][15]))==b''
    assert call(4,struct.pack('>I',200))==b''
    first=len(events);before=performance_frames
    poll(4,True)
    label=f'engine-{engine}-rpm-{rpm}-speed-{speed}-distance-{distance}-state-{guidance_state}'
    shot(label);case=dict(label=label,engine_state=engine,rpm=rpm,speed=speed,distance=distance,guidance_state=guidance_state,selection=selection,events=events[first:],performance_frames=performance_frames-before);cases.append(case);print('CASE',case,flush=True)
 for method,body in withdrawal(a):assert call(method,body)==b''
 graph=False

 assert call(9,ccp(0))==b''

finally:
 errors=[]
 try:
  if a:
   try:assert call(9,ccp(0))==b''
   except Exception as e:errors.append('CCP restore: '+str(e))
  if selection and selection[0]==0 and performance_frames:
   frame_no+=1;cleanup_frames+=1
   raw=frame(Image.new('RGBA',(277,160)),frame_no,selection[0])
   for datagram in pieces(raw,frame_no):video.sendto(datagram,('127.0.0.1',ports['video']['port']))
  if graph:
   for method,body in withdrawal(a):
    try:assert call(method,body)==b''
    except Exception as e:errors.append(str(e))
  if attempted:
   try:assert call(8,check)==b'';assert call(2,check+b'\x02')==b'\0'
   except Exception as e:errors.append(str(e))
  if sink.tcp:
   msg=bytearray(subscribe_message(sink.tcp.getsockname()[1],sink._next()));msg[33:36]=bytes(3);sink._sd_send(bytes(msg));unsubscribe_sent=True
  sink.close()
  bus(0,0,0)
  time.sleep(10)
  for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',evidence/f'sink-watch-video-cleared-{display}.png')
 finally:
  sink.close();video.close();sock.close()
  can_stop.set();bus_thread.join(2);can_socket.close()
  (evidence/"can-inputs.json").write_text(json.dumps(dict(events=bus_events,counts=can_counts,limits="RPM/engine encoding is inherited from emulator controls and marked unverified for this family; speed is verified. External loopback input only, not internal state override."),indent=2))
  (evidence/'sink-watch-video-report.json').write_text(json.dumps({'transactions':rows,'cases':cases,'sink_events':events,'selection':selection,'frames':frame_no,'performance_frames':performance_frames,'cleanup_frames':cleanup_frames,'unsubscribe_sent':unsubscribe_sent,'cleanup_errors':errors,'visual_pass':False,'car_ready':False},indent=2))
