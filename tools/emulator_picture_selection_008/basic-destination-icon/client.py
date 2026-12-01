from pathlib import Path
import sys,json,socket,struct,hashlib,time
root=Path.cwd();work=root/'outputs/hud-full-emulator-008'
sys.path.insert(0,str(root/'work/hmiemu-reference'))
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from hmiemu.ports.someip_gate import ric_string
ports=json.loads((work/'supra-mid/run/ports.json').read_text());sock=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sock.settimeout(8)
rows=[];seq=0;adapt_enabled=False

def read(n):
 b=b''
 while len(b)<n:
  r=sock.recv(n-len(b))
  if not r:raise RuntimeError('connection closed')
  b+=r
 return b

def call(method,body):
 global seq
 if adapt_enabled and method==9 and len(body)==59 and body[8]==33 and body[30] in (2,4,7,8):
  b=bytearray(body);struct.pack_into('>I',b,len(b)-4,0x01000009);body=bytes(b)
 seq+=1;q=struct.pack('>HHIHHBBBB',0xb006,method,8+len(body),0x5348,seq,1,1,0,0)+body
 (evidence/f'stage-picture-wire-{seq:02d}-request.bin').write_bytes(q);sock.sendall(q)
 for _ in range(12):
  h=read(16);svc,meth,length,client,session,proto,interface,kind,rc=struct.unpack('>HHIHHBBBB',h)
  assert 8<=length<=65544
  b=read(length-8)
  if svc==0xffff:continue
  if session!=seq:continue
  assert (svc,meth,client,kind,rc)==(0xb006,method,0x5348,128,0),(svc,meth,client,kind,rc)
  (evidence/f'stage-picture-wire-{seq:02d}-response.bin').write_bytes(h+b)
  rows.append({'method':method,'session':seq,'body_bytes':len(body),'response':b.hex(),'sha256':hashlib.sha256(body).hexdigest()});print(rows[-1],flush=True);return b
 raise RuntimeError('response mismatch')
from run_corrected_pip_trial import plan
from pip_trial import steps,withdrawal
from ric_guiding import encode_high_roundabout_body
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra
from PIL import Image
import shutil,os
evidence=root/os.environ["HUD_REPLAY_EVIDENCE"]
model_type=int(os.environ['HUD_PICTURE_MODEL']);assert model_type==5
errors=[];active=False;uploaded=False;a=None;cases=[]
variants=json.loads((root/'outputs/hud-startup-replay-2026-11-30/ccp-capture-roundtrips.json').read_text())['cases']
def ccp(case):
 payload=bytes.fromhex(variants[case]['wire']);assert len(payload)==58 and payload[:5]==bytes.fromhex('1100000011')
 return struct.pack('>IIBII',200,0x11000000,17,58,1)+payload
def shot(name):
 for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',evidence/f'stage-picture-{name}-{display}.png')
try:
 result=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1))
 from ric_lifecycle import Reader
 rr=Reader(result);assert rr.u32()==200;entries=Reader(rr.take(rr.u32()));slots={}
 while entries.pos<len(entries.data):
  size,tag=entries.u32(),entries.u32();data=entries.take(size)
  if tag==(19 if model_type==7 else 1) and len(data)>=10 and data[:2]==bytes((tag,model_type)):slots[data[1]]=struct.unpack('>II',data[2:10])
 assert len(slots)==1 and model_type in slots,slots
 count,offset=slots[model_type];assert 0<count<=64 and offset==model_type<<24
 selected_model=offset+count-1
 profile=(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin').read_bytes()
 a=plan((evidence/'stage-picture-wire-01-response.bin').read_bytes(),profile,'day',69);a['resource_id']=0x01000009
 check=struct.pack('>II',200,a['resource_id']);assert call(4,struct.pack('>I',200))==b''
 assert call(2,check+b'\1')==b'\0'
 assert call(9,ccp(0))==b'';assert call(4,struct.pack('>I',200))==b'';time.sleep(3);shot('baseline')

 def high(kind,rid):
  payload=struct.pack('>IBBH',selected_model,5,maneuver_type,1)
  return struct.pack('>IIBII',200,selected_model,5,len(payload),1)+payload
 from b006_distance import replace_distance
 kind=1;maneuver_type=1;a['models'][7]=selected_model
 for width,height in ((150,36),(408,132)):
  source=Image.open(root/'outputs/hud-008-resource-selection-2026-11-30/image-focused-bundle/perf/perf-0.png').convert('RGBA').resize((width,height))
  adapt_enabled=True;uploaded=True;assert call(3,encode_bitmap_body(200,a['resource_id'],1,(width,height),encode_bgra(source.tobytes('raw','BGRA'))))==b''
  assert call(2,check+b'\1')==b'\1';active=True
  for method,body in steps(a):
   if method==11:body=high(kind,a['resource_id'])
   assert call(method,body)==b''
  time.sleep(5)
  method,template=a['support_start'][1];assert method==10
  for distance_value in (484,):
   assert call(10,replace_distance(bytes.fromhex(template),distance_value))==b''
   description=next(body for method,body in steps(a) if method==10 and body[8]==15)
   assert call(10,description)==b''
   time.sleep(5);label=f'{width}-distance-{distance_value}';shot(label);cases.append(dict(width=width,height=height,model_type=model_type,distance_value=distance_value,label=label))
  from pip_trial import state
  for guidance_state in (2,4,7,8):
   for maneuver_type in range(6):
    assert call(11,high(kind,a['resource_id']))==b''
    assert call(10,replace_distance(bytes.fromhex(template),484))==b''
    assert call(10,description)==b'';assert call(9,state(a,guidance_state,a['models'][15]))==b'';assert call(4,struct.pack('>I',200))==b''
    time.sleep(2);label=f'{width}-state-{guidance_state}-maneuver-{maneuver_type}';shot(label)
    cases.append(dict(width=width,height=height,model_type=model_type,maneuver_type=maneuver_type,guidance_state=guidance_state,label=label))
  adapt_enabled=False
  assert call(9,ccp(0))==b''
  for method,body in withdrawal(a):
   if method==11:body=high(kind,0xffffffff)
   assert call(method,body)==b''
  active=False
  assert profile[:4]==b'SHP1'
  setup_n,clear_n=struct.unpack_from('>HH',profile,4);at=8;commands=[]
  for _ in range(setup_n+clear_n):
   method,size=struct.unpack_from('>HI',profile,at);at+=6;commands.append((method,profile[at:at+size]));at+=size
  assert at==len(profile)
  try:
   for method,body in commands[:setup_n]:assert call(method,body)==b''
   time.sleep(8);shot(f'{width}-positive-road-control')
  finally:
   for method,body in commands[setup_n:]:assert call(method,body)==b''
  assert call(8,check)==b'';assert call(2,check+b'\1')==b'\0';uploaded=False
  time.sleep(3);shot(f'{width}-cleared')

finally:
 adapt_enabled=False
 if a:
  try:assert call(9,ccp(0))==b''
  except Exception as e:errors.append('CCP restore: '+str(e))
  if active:
   for method,body in withdrawal(a):
    try:
     if method==11:body=high(kind,0xffffffff)
     assert call(method,body)==b''
    except Exception as e:errors.append(str(e))
  if uploaded:
   try:assert call(8,check)==b'';assert call(2,check+b'\1')==b'\0'
   except Exception as e:errors.append(str(e))
  try:assert call(4,struct.pack('>I',200))==b''
  except Exception as e:errors.append(str(e))
  time.sleep(8);shot('final-cleared')
 sock.close();(evidence/'stage-picture-report.json').write_text(json.dumps(dict(transactions=rows,cases=cases,cleanup_errors=errors,car_ready=False,limits='External basic DestinationReached model5/tag1 (no image member), paired with uploaded list-state icon; maneuver types0..5 and guidance states2/4/7/8; native producer schema. This is not high-destination model49. Stage14 inherited from earlier test, not observed internally here. Explicit CCP case0 checkpoint restored; no claim of original pre-session CCP restoration. Full-size source exceeds advertised dimensions and is offline only. No receiver code or V1 changes.'),indent=2))

assert not errors, errors
