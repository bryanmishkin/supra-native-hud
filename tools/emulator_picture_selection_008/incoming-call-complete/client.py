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
 (evidence/f'popup-wire-{seq:02d}-request.bin').write_bytes(q);sock.sendall(q)
 for _ in range(12):
  h=read(16);svc,meth,length,client,session,proto,interface,kind,rc=struct.unpack('>HHIHHBBBB',h)
  assert 8<=length<=65544
  b=read(length-8)
  if svc==0xffff:continue
  if session!=seq:continue
  assert (svc,meth,client,kind,rc)==(0xb00e,method,0x5348,128,0),(svc,meth,client,kind,rc)
  (evidence/f'popup-wire-{seq:02d}-response.bin').write_bytes(h+b)
  rows.append({'method':method,'session':seq,'body_bytes':len(body),'response':b.hex(),'sha256':hashlib.sha256(body).hexdigest()});print(rows[-1],flush=True);return b
 raise RuntimeError('response mismatch')

from b00e_bitmap_trial import focus
from PIL import Image
import shutil,copy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from popup_codec import encode,decode
fixture=json.loads((root/'outputs/hud-causal-analysis-2026-11-20/door-models.json').read_text())['unique']
def convert(raw):
 b=bytearray(bytes.fromhex(raw));b[8]=23;b[21]=23;b[13:17]=struct.pack('>I',4)
 b[4:8]=struct.pack('>I',0x67);b[17:21]=struct.pack('>I',0x67)
 b+=ric_string('')+ric_string('')+struct.pack('>I',0)+ric_string('');b[9:13]=struct.pack('>I',len(b)-17)
 return bytes(b)
original=convert(fixture[0]['body_hex']);restore=convert(fixture[1]['body_hex']);model=decode(original)
assert encode(**model)==original and encode(**decode(restore))==restore

selection_fixtures=json.loads((root/'outputs/hud-causal-analysis-2026-11-20/phone-models.json').read_text())['unique'][1:3]
selection_ids=(0x2c000005,0x13000005)
def selection_body(i,selected):
 b=bytearray(bytes.fromhex(selection_fixtures[i]['body_hex']));b[4:8]=struct.pack('>I',selection_ids[i]);b[17:21]=struct.pack('>I',selection_ids[i])
 if i==0:b[-2:]=b'\x00\x00' if selected else b'\xff\xff'
 return bytes(b)
rid=0x01000009;textids=(0x03000063,0x03000062);attempted=[];graph=False;errors=[];cases=[]
def textbody(r,text):
 payload=struct.pack('>IBBB',r,3,0,3)+ric_string(text)
 return struct.pack('>IIBII',100,r,3,len(payload),4)+payload
def snap(label):
 for d in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{d}.png',evidence/f'popup-{label}-{d}.png')
def check(r,t):return struct.pack('>II',100,r)+bytes([t])
try:
 result=call(1,(Path(__file__).resolve().parent/'create-b00e-0.bin').read_bytes()[16:]);assert result[:4]==struct.pack('>I',100)
 from ric_lifecycle import Reader
 rr=Reader(result);assert rr.u32()==100;entries=Reader(rr.take(rr.u32()));found=False;selection_slots=set()
 while entries.pos<len(entries.data):
  n,t=entries.u32(),entries.u32();v=entries.take(n)
  if t==1 and len(v)>=10 and v[1] in (19,44):
   count,offset=struct.unpack('>II',v[2:10]);assert count==6;selection_slots.add(offset+count-1)
  if t==8 and v[:2]==bytes([8,23]):
   count,offset=struct.unpack('>II',v[2:10]);assert count==1 and offset==0x17000000;found=True
 assert found and selection_slots==set(selection_ids),'Unexpected popup or selection allocation'
 for i in (0,1):assert call(9,selection_body(i,False))==b''
 assert call(11,restore)==b''
 assert call(4,struct.pack('>I',100))==b'';time.sleep(3);snap('baseline')
 for r,t in zip(textids,('PERF HUD TEST','BOOST -- PSI')):
  assert call(2,check(r,3))==b'\0';attempted.append((r,3));assert call(3,textbody(r,t))==b'';assert call(2,check(r,3))==b'\1'
 assert call(2,check(rid,1))==b'\0';attempted.append((rid,1))
 graph=True
 assert call(11,original)==b'';assert call(9,focus(0x67))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5);snap('factory-control')
 for i in (0,1):assert call(9,selection_body(i,True))==b''
 model['trailing_references'][2:4]=list(selection_ids)
 model['metadata']=[0,0,1,2,1,2]
 model['rows']=[[[0x07000066,1],[textids[0],1]]]
 assert call(11,encode(**model))==b'';assert call(9,focus(0x67))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5);snap('selected-factory-control')
 m=copy.deepcopy(model);m['rows']=[[[0x07000066,1],[textids[1],1]] for _ in range(3)]
 m['metadata']=[0,0,3,2,3,2]
 m['caller_strings']=['PERF HUD TEST','BOOST -- PSI','RPM 4250']
 m['header_reference']=textids[0]
 m['trailing_references'][0:2]=list(textids)
 assert call(11,encode(**m))==b'';assert call(9,focus(0x67))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5);snap('text-control')
 m=copy.deepcopy(model)
 for width,height,field in [(w,h,f) for w,h in ((28,28),(128,128),(408,132)) for f in ('content','header','icon','caller-value')]:
  source=Image.open(root/'outputs/hud-008-resource-selection-2026-11-30/image-focused-bundle/perf/perf-0.png').convert('RGBA').resize((width,height))
  assert call(3,encode_bitmap_body(100,rid,1,(width,height),encode_bgra(source.tobytes('raw','BGRA'))))==b'';assert call(2,check(rid,1))==b'\1'
  candidate=copy.deepcopy(m)
  if field=='header':candidate['header_reference']=rid
  elif field=='caller-value':candidate['caller_value']=rid
  elif field=='icon':candidate['rows'][0][0][0]=rid
  else:candidate['rows'][0][1][0]=rid
  assert call(11,encode(**candidate))==b'';assert call(9,focus(0x67))==b'';assert call(4,struct.pack('>I',100))==b'';time.sleep(5)
  label=f'{width}-{height}-{field}';snap(label);cases.append(dict(label=label,width=width,height=height,field=field))
finally:
 if graph:
  for method,body in [(9,focus(0xffffffff)),(4,struct.pack('>I',100)),(11,restore),(9,selection_body(0,False)),(9,selection_body(1,False)),(4,struct.pack('>I',100))]:
   try:assert call(method,body)==b''
   except Exception as e:errors.append(repr(e))
 if not errors:
  for r,t in attempted:
   try:assert call(8,struct.pack('>II',100,r))==b'';assert call(2,check(r,t))==b'\0'
   except Exception as e:errors.append(repr(e))
 time.sleep(10);snap('cleared');sock.close()
 (evidence/'popup-report.json').write_text(json.dumps(dict(transactions=rows,cases=cases,cleanup_errors=errors,scope='IncomingCall model0x67/type23/tag4, GenericList plus CallerInfo string/string/u32/string confirmed against factory producer. CallerInfo u32 bitmap substitution is an explicit hypothesis; two-column metadata and content column1 are hypotheses tested here; captured empty table is the explicit initial and restored checkpoint. Explicit selection models use the last advertised type44/type19 slots, with index0 while active and the established absent-selection checkpoint restored. Their wire shapes derive from the captured phone selector, not its original identities. Bitmap consumer and full area are hypotheses, not inferred from ACK. Oversize408x132 source offline only. Initial model snapshots not obtained; captured template restored, focus withdrawn and owned resources removed. No receiver or V1 changes.'),indent=2))

assert not errors, errors
