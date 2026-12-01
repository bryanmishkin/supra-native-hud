from pathlib import Path
import sys,json,socket,struct,hashlib,time
root=Path.cwd();work=root/'outputs/hud-full-emulator-008'
import os
evidence=Path(os.environ['HUD_REPLAY_EVIDENCE'])
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.ports.someip_gate import ric_string
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra
ports=json.loads((work/'supra-mid/run/ports.json').read_text());sock=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sock.settimeout(8)
rows=[];seq=0

def read(n):
 b=b''
 while len(b)<n:
  r=sock.recv(n-len(b))
  if not r:raise RuntimeError('connection closed')
  b+=r
 return b

def call(method,body):
 global seq
 seq+=1;q=struct.pack('>HHIHHBBBB',0xb00e,method,8+len(body),0x5348,seq,1,1,0,0)+body
 (evidence/f'door-wire-{seq:02d}-request.bin').write_bytes(q);sock.sendall(q)
 for _ in range(12):
  h=read(16);svc,meth,length,client,session,proto,interface,kind,rc=struct.unpack('>HHIHHBBBB',h)
  assert 8<=length<=65544
  b=read(length-8)
  if svc==0xffff:continue
  if session!=seq:continue
  assert (svc,meth,client,kind,rc)==(0xb00e,method,0x5348,128,0),(svc,meth,client,kind,rc)
  (evidence/f'door-wire-{seq:02d}-response.bin').write_bytes(h+b)
  rows.append({'method':method,'session':seq,'body_bytes':len(body),'response':b.hex(),'sha256':hashlib.sha256(body).hexdigest()});print(rows[-1],flush=True);return b
 raise RuntimeError('response mismatch')

from b00e_bitmap_trial import focus
from PIL import Image
import shutil,copy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from door_codec import encode,decode
fixture=json.loads((root/'outputs/hud-causal-analysis-2026-11-20/door-models.json').read_text())['unique']
original=bytes.fromhex(fixture[0]['body_hex']);model=decode(original);assert encode(**model)==original
restore=bytes.fromhex(fixture[1]['body_hex']);assert encode(**decode(restore))==restore
rid=0x01000009;textids=(0x03000063,0x03000062);attempted=[];graph=False;errors=[];cases=[]
def textbody(r,text):
 payload=struct.pack('>IBBB',r,3,0,3)+ric_string(text)
 return struct.pack('>IIBII',100,r,3,len(payload),4)+payload
def snap(label):
 for d in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{d}.png',evidence/f'door-{label}-{d}.png')
def check(r,t):return struct.pack('>II',100,r)+bytes([t])
try:
 result=call(1,ric_string('BMW.IC.List')+ric_string('ICListController')+ric_string('')+struct.pack('>III',3,3,1));assert result[:4]==struct.pack('>I',100)
 assert call(11,restore)==b''
 assert call(4,struct.pack('>I',100))==b'';time.sleep(3);snap('baseline')
 for r,t in zip(textids,('PERF HUD TEST','BOOST -- PSI')):
  assert call(2,check(r,3))==b'\0';attempted.append((r,3));assert call(3,textbody(r,t))==b'';assert call(2,check(r,3))==b'\1'
 assert call(2,check(rid,1))==b'\0';attempted.append((rid,1))
 graph=True
 assert call(11,original)==b'';assert call(9,focus(0x69))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5);snap('factory-control')
 m=copy.deepcopy(model);m['rows'][0][0][0]=textids[0]
 assert call(11,encode(**m))==b'';assert call(9,focus(0x69))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5);snap('text-control')
 m=copy.deepcopy(model)
 for width,height,field in [(28,28,'content'),(28,28,'header'),(128,128,'content'),(128,128,'header'),(408,132,'content'),(408,132,'header')]:
  source=Image.open(root/'outputs/hud-008-resource-selection-2026-11-30/image-focused-bundle/perf/perf-0.png').convert('RGBA').resize((width,height))
  assert call(3,encode_bitmap_body(100,rid,1,(width,height),encode_bgra(source.tobytes('raw','BGRA'))))==b'';assert call(2,check(rid,1))==b'\1'
  candidate=copy.deepcopy(m)
  if field=='header':candidate['header_reference']=rid
  else:candidate['rows'][0][0][0]=rid
  assert call(11,encode(**candidate))==b'';assert call(9,focus(0x69))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5)
  label=f'{width}-{height}-{field}';snap(label);cases.append(dict(label=label,width=width,height=height,field=field))
finally:
 if graph:
  for method,body in [(9,focus(0xffffffff)),(4,struct.pack('>I',100)),(11,restore),(4,struct.pack('>I',100))]:
   try:assert call(method,body)==b''
   except Exception as e:errors.append(repr(e))
 if not errors:
  for r,t in attempted:
   try:assert call(8,struct.pack('>II',100,r))==b'';assert call(2,check(r,t))==b'\0'
   except Exception as e:errors.append(repr(e))
 time.sleep(10);snap('cleared');sock.close()
 (evidence/'door-report.json').write_text(json.dumps(dict(transactions=rows,cases=cases,cleanup_errors=errors,scope='Captured door-event model69/type25/tag6 table roundtrips exactly. Its own header and sole cell references are tested; captured empty table is the explicit initial and restored checkpoint. No phone selection models are borrowed. Bitmap consumer and full area are hypotheses, not inferred from ACK. Oversize408x132 source offline only. Initial model snapshots not obtained; captured template restored, focus withdrawn and owned resources removed. No receiver or V1 changes.'),indent=2))
