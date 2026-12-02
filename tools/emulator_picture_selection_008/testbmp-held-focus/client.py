"""Unmodified-interface positive control: streamed images in existing list icon."""
from pathlib import Path
import sys,socket,struct,json,time,hashlib,os
from PIL import Image
import numpy as np

def exercise(ctx):
 root,work,out,shot=(ctx[k] for k in ('root','work','out','shot'))
 sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from ric_resource import encode_bitmap_body
 from ric_rle32 import encode_bgra
 from b00e_entertainment import decode,encode
 from verify_hud_perf_bitmap_008 import render
 fixture=root/'outputs/hud-table-selection-trace-2026-11-30'
 def packet(n):
  data=(fixture/f'full-image-wire-{n:02d}-request.bin').read_bytes()
  return struct.unpack_from('>H',data,2)[0],data[16:]
 ports=json.loads((work/'supra-mid/run/ports.json').read_text());wire=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=5);wire.settimeout(5)
 seq=0;rows=[];cases=[];errors=[];owned=set();active=False
 def read(n):
  data=b''
  while len(data)<n:
   part=wire.recv(n-len(data))
   if not part:raise RuntimeError('wire closed')
   data+=part
  return data
 def call(method,body):
  nonlocal seq
  seq+=1;q=struct.pack('>HHIHHBBBB',0xb00e,method,len(body)+8,0x5348,seq,1,1,0,0)+body
  (out/f'live-{seq:03d}-request.bin').write_bytes(q);wire.sendall(q)
  for _ in range(20):
   h=read(16);svc,m,l,c,s,p,i,k,rc=struct.unpack('>HHIHHBBBB',h);assert 8<=l<=65544;b=read(l-8)
   if svc==0xffff or s!=seq:continue
   assert (svc,m,c,p,i,k,rc)==(0xb00e,method,0x5348,1,1,128,0)
   (out/f'live-{seq:03d}-response.bin').write_bytes(h+b);rows.append({'method':method,'seq':seq,'response':b.hex()});return b
  raise RuntimeError('unmatched reply')
 def rgb(p):return np.asarray(Image.open(p).convert('RGB'))
 reference={};start=None
 testbmp_active=os.environ.get('TESTBMP_ACTIVE')=='1'
 testbmp_control=rgb(out/'testbmp-before-hud.png')[54:186,36:444] if testbmp_active else None
 try:
  for attempt in range(3):
   try:
    created=call(*packet(1));break
   except (ConnectionError,TimeoutError,RuntimeError) as e:
    if attempt==2:raise
    rows.append({'create_transport_retry':attempt+1,'error':repr(e)});wire.close();time.sleep(2)
    wire=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=5);wire.settimeout(5)
  assert created[:4]==struct.pack('>I',100)
  assert call(4,struct.pack('>I',100))==b''
  for rid in (0x01000008,0x01000009):assert call(2,struct.pack('>II',100,rid)+b'\1')==b'\0'
  model=decode(packet(6)[1]);start=time.monotonic()
  for i in range(40):
   variant=(0,1,1,0)[i%4];rid=0x01000008+i%2;im=render(variant)
   # Upload every frame, including replacement of each already-present inactive ID.
   owned.add(rid);assert call(3,encode_bitmap_body(100,rid,1,(408,132),encode_bgra(im.tobytes('raw','BGRA'))))==b''
   assert call(2,struct.pack('>II',100,rid)+b'\1')==b'\1'
   for row in model['rows']:row[0][0]=rid
   active=True;assert call(11,encode(**model))==b''
   for n in (7,8,9):assert call(*packet(n))==b''
   assert call(4,struct.pack('>I',100))==b''
   time.sleep(.4 if i>1 else 2)
   label=f'external-{i:02d}';shot(label);frame=rgb(out/f'{label}-hud.png')
   if variant not in reference:reference[variant]=frame
   cases.append({'frame':i,'variant':variant,'resource_id':hex(rid),'matches_variant_control':bool(np.array_equal(frame,reference[variant])),'source_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'testbmp_matches_uploaded_pixels':bool(np.array_equal(frame[54:186,36:444],np.asarray(im.convert('RGB')))) if testbmp_active else None,'testbmp_crop_unchanged':bool(np.array_equal(frame[54:186,36:444],testbmp_control)) if testbmp_active else None,'elapsed':time.monotonic()-start})
  if not testbmp_active:assert not np.array_equal(reference[0],reference[1]),'A/B external controls identical'
 except BaseException as e:errors.append(repr(e));raise
 finally:
  if active:
   for n in (11,12,13,14):
    try:assert call(*packet(n))==b''
    except Exception as e:errors.append('withdraw '+repr(e))
  for rid in owned:
   try:
    assert call(8,struct.pack('>II',100,rid))==b''
    assert call(2,struct.pack('>II',100,rid)+b'\1')==b'\0'
   except Exception as e:errors.append('remove '+repr(e))
  wire.close()
  if testbmp_active:ctx['exchange'](bytes.fromhex('3102a102'))
  time.sleep(3);shot('external-cleared')
  clean={d:int(np.any(rgb(out/f'baseline-{d}.png')!=rgb(out/f'external-cleared-{d}.png'),axis=2).sum()) for d in ('hud','cluster')}
  changed={}
  if len(reference)==2:
   y,x=np.where(np.any(reference[0]!=reference[1],axis=2));changed={'pixels':len(x),'bbox':[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None}
  (out/'external-updates.json').write_text(json.dumps({'scope':'Ordinary external B00E uploads, replacement of reused IDs, and republication of the SAME active focus without withdrawal or STOP during streaming. Existing list icon destination, NOT TestBmp or full-area proof. No debugger or runtime writes in this run.','frames':cases,'transactions':rows,'errors':errors,'ab_difference':changed,'cleanup_changed_pixels':clean},indent=2))
