from pathlib import Path
import sys,json,socket,struct,hashlib,time
import os,signal,shutil,subprocess,csv
root=Path(os.environ['HUD_WORKSPACE']);work=Path(os.environ['STOCK_SWAP_WORK'])
evidence=Path(os.environ['HUD_REPLAY_EVIDENCE'])
def cancel(*_):raise KeyboardInterrupt('V2 cancelled')
signal.signal(signal.SIGTERM,cancel)
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.ports.someip_gate import ric_string
ports=json.loads((work/'supra-mid/run/ports.json').read_text());sock=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sock.settimeout(8);sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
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
 seq+=1;q=struct.pack('>HHIHHBBBB',0xb006,method,8+len(body),0x5348,seq,1,1,0,0)+body
 (evidence/f'graphical-wire-{seq:02d}-request.bin').write_bytes(q);sock.sendall(q)
 for _ in range(12):
  h=read(16);svc,meth,length,client,session,proto,interface,kind,rc=struct.unpack('>HHIHHBBBB',h)
  assert 8<=length<=65544
  b=read(length-8)
  if svc==0xffff:continue
  if session!=seq:continue
  assert (svc,meth,client,kind,rc)==(0xb006,method,0x5348,128,0),(svc,meth,client,kind,rc)
  (evidence/f'graphical-wire-{seq:02d}-response.bin').write_bytes(h+b)
  rows.append({'method':method,'session':seq,'body_bytes':len(body),'response':b.hex(),'sha256':hashlib.sha256(body).hexdigest()});print(rows[-1],flush=True);return b
 raise RuntimeError('response mismatch')
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra
cases=[];attempted=set();errors=[];graph=False
factory_fixture=os.environ.get('HUD_FACTORY_SPORT_FIXTURE')=='1'
refinement=os.environ.get('HUD_REFINEMENT_FIXTURE')=='1'
demo='v2-refinement-demo' if refinement else 'v2-factory-sport-demo' if factory_fixture else 'v2-perf-demo'
from verify_hud_perf_bitmap_008 import render
for j in range(8):
 im=render(j%2);im.save(evidence/f'uploaded-{j:02d}.png');(evidence/f'perf-{j:03d}.bgra').write_bytes(im.tobytes('raw','BGRA'))
fixture_rows=list(csv.DictReader((evidence/'refinement.csv').open())) if refinement else []
profile=(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin').read_bytes()
assert hashlib.sha256(profile).hexdigest()=='f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791'
setup_n,clear_n=struct.unpack_from('>HH',profile,4);at=8;commands=[]
for _ in range(setup_n+clear_n):
 method,size=struct.unpack_from('>HI',profile,at);at+=6;commands.append((method,profile[at:at+size]));at+=size
assert at==len(profile)
def snap(label):
 for display in ('hud','cluster'):shutil.copyfile(work/f'supra-mid/out/{display}.png',evidence/f'graphical-{label}-{display}.png')
def check(rid):return struct.pack('>II',200,rid)+b'\1'
def select(rid,initial):
 for i,(method,body) in enumerate(commands[:setup_n]):
  if not initial and i!=4:continue
  if i==4:
   assert body[32:36]==struct.pack('>I',0x01000009)
   body=body[:32]+struct.pack('>I',rid)+body[36:]
  assert call(method,body)==b''
try:
 result=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1));assert result[:4]==struct.pack('>I',200)
 assert call(4,struct.pack('>I',200))==b'';time.sleep(3);snap('baseline')
 for rid in (0x01000008,0x01000009):assert call(2,check(rid))==b'\0'
 previous=None
 for index in range(8):
  started=time.monotonic();rpm=int(fixture_rows[index]["rpm"]) if refinement else 1500+index*90 if index<60 else 6700
  rid=(0x01000009,0x01000008)[index%2]
  pixels=(evidence/f'perf-{index:03d}.bgra').read_bytes();assert len(pixels)==408*132*4
  attempted.add(rid)
  assert call(3,encode_bitmap_body(200,rid,1,(408,132),encode_bgra(b''.join(pixels[i+2:i+3]+pixels[i+1:i+2]+pixels[i:i+1]+pixels[i+3:i+4] for i in range(0,len(pixels),4)))))==b''
  phase['name']=f'upload-{index:02d}'
  selector=(0x5c,0x5d)[index%2]
  if index==0:
   graph=True;select(rid,True);time.sleep(2);shot('uploaded-positive-control')
  if index<4:exchange(bytes([0x31,1,0xa1,2,selector,0,0,0]))
  graph=True;select(rid,False)
  if index>=4:exchange(bytes([0x31,1,0xa1,2,selector,0,0,0]))
  time.sleep(1);shot(f'rebind-{index:02d}')
  if previous is not None:
   assert call(8,struct.pack('>II',200,previous))==b''
   assert call(2,check(previous))==b'\0'
  previous=rid
  elapsed=time.monotonic()-started
  # No graph rebuild, queued frames or delay added after the cadence deadline.
  time.sleep(max(0,.1-elapsed))
  label=f'v2-{index:02d}-{rpm}'
  if index in range(8):
   time.sleep(1);snap(label)
  cases.append(dict(label=label,rpm=rpm,width=408,height=132,synthetic=True,factory_format_fixture=factory_fixture,refinement_fixture=refinement,live_boost=False,update_ms=elapsed*1000,pixel_sha256=hashlib.sha256(pixels).hexdigest()))

 phase['name']='guidance-resume-control'
 exchange(bytes.fromhex('3102a102'));time.sleep(3);shot('uploaded-resume-control')
finally:
 if graph:
  for method,body in commands[setup_n:]:
   try:assert call(method,body)==b''
   except Exception as e:errors.append(repr(e))
 if not errors:
  for rid in sorted(attempted):
   try:
    if call(2,check(rid))==b'\0':continue
    assert call(8,struct.pack('>II',200,rid))==b''
    assert call(2,check(rid))==b'\0'
   except Exception as e:errors.append(repr(e))
 time.sleep(15);snap('cleared');sock.close()
 (evidence/'graphical-report.json').write_text(json.dumps(dict(transactions=rows,cases=cases,cleanup_errors=errors,scope=('Synthetic readability/motion/expiry stress values. ' if refinement else 'Factory-format synthetic sport messages through C++ decoding/composition/rendering; RPM fixture, unavailable boost. ' if factory_fixture else 'Synthetic direct performance values. ')+'Full408x132 custom source through external Guidance input plus TestBmp selector replacement, before/after reference publication; destination not assumed. Factory profile setup/withdrawal, owned slots8/9. No vehicle, V1 or firmware changes.'),indent=2))
assert not errors,errors
