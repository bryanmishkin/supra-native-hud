"""Emulator-only live bitmap experiment. Debugger writes are NOT stock delivery."""
import struct,hashlib
from PIL import Image,ImageDraw,ImageFont

def exercise(ctx):
 root,work,out,exchange,shot,results=(ctx[k] for k in ('root','work','out','exchange','shot','results'))
 import sys,socket,time,threading,json
 sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
 sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from qgdb import G
 from ric_resource import encode_bitmap_body
 from ric_rle32 import encode_bgra
 from hmiemu.ports.someip_gate import ric_string
 class Debug(G):
  def __init__(self,port):
   self.k=socket.create_connection(('127.0.0.1',port));self.k.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
   self.buf=b'';self.bps=set();self.cmd('qSupported')
  def cmd(self,p):
   self.send(p);v=self.recv(5)
   if v is None:raise TimeoutError(p[:60])
   return v
  def stop(self):
   self.k.sendall(b'\x03');v=self.recv(.05)
   if v is None:
    v=self.cmd('?')
    if not v.startswith((b'T',b'S')):raise RuntimeError('unexpected stop status '+repr(v))
   return v
 g=None;wire=None;allocated=False;pixelptr=None;original=None;records=[];seq=0;bps=set();report={'scope':'External delivery with explicit emulator-only debugger binding adapter, not a stock external full-area interface.','records':records}
 def freeze():g.stop()
 def resume():g.send('c')
 def bp(a):assert g.cmd('Z1,%x,2'%a)==b'OK';bps.add(a)
 def unbp(a):assert g.cmd('z1,%x,2'%a)==b'OK';bps.discard(a)
 def writemem(addr,data):
  for o in range(0,len(data),1024):
   b=data[o:o+1024];assert g.cmd('M%x,%x:%s'%(addr+o,len(b),b.hex()))==b'OK'
 def read(n):
  b=b''
  while len(b)<n:
   part=wire.recv(n-len(b))
   if not part:raise RuntimeError('wire closed')
   b+=part
  return b
 def call(method,body):
  nonlocal seq
  seq+=1;q=struct.pack('>HHIHHBBBB',0xb00e,method,len(body)+8,0x5348,seq,1,1,0,0)+body
  (out/f'upload-{seq:03d}-request.bin').write_bytes(q);wire.sendall(q)
  for _ in range(20):
   h=read(16);svc,m,l,c,s,p,i,k,rc=struct.unpack('>HHIHHBBBB',h);assert 8<=l<=65544;b=read(l-8)
   if svc==0xffff:continue
   if s!=seq:continue
   assert (svc,m,c,p,i,k,rc)==(0xb00e,method,0x5348,1,1,128,0)
   (out/f'upload-{seq:03d}-response.bin').write_bytes(h+b)
   records.append({'kind':'upload','method':method,'sequence':seq,'response':b.hex()});return b
  raise RuntimeError('unmatched response')
 def observe(label,expected):
  time.sleep(.8);shot(label);actual=Image.open(out/f'{label}-hud.png').convert('RGBA').crop((36,54,444,186))
  matches=actual.convert('RGB').tobytes()==expected.convert('RGB').tobytes()
  records.append({'kind':'scene','label':label,'exact_408x132_match':matches});return matches
 try:
  from verify_hud_perf_bitmap_008 import render
  fixture=root/'outputs/hud-table-selection-trace-2026-11-30'
  def packet(n):
   q=(fixture/f'full-image-wire-{n:02d}-request.bin').read_bytes();return struct.unpack_from('>H',q,2)[0],q[16:]
  ports=json.loads((work/'supra-mid/run/ports.json').read_text());wire=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=5);wire.settimeout(5)
  assert call(*packet(1))[:4]==struct.pack('>I',100)
  check=struct.pack('>II',100,0x01000009);assert call(2,check+b'\1')==b'\0'
  g=Debug(13347);freeze();resume();time.sleep(.3)
  report['scope']='External B00E upload -> native RLE decoder -> EXPLICIT DEBUGGER COPY/CHANNEL ADAPTER -> native TestBmp binding -> HUD. No factory external binding command is claimed; no image files changed. Interleaves list focus and TestBmp STOP; not continuous flicker-free streaming.'
  code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
  for i in range(12):
   im=render(0);draw=ImageDraw.Draw(im)
   draw.rectangle((20,45,220,95),fill=(0,0,0,255));draw.text((21,46),f'{4700+i*100:,}',font=ImageFont.load_default(size=48),fill=(95,95,95,255))
   draw.rectangle((144,116,270,131),fill=(0,0,0,255));draw.text((145,117),f'EXTERNAL FRAME {i}',font=ImageFont.load_default(size=11),fill=(95,95,95,255))
   im.save(out/f'expected-external-{i}.png');started=time.monotonic()
   allocated=True;assert call(3,encode_bitmap_body(100,0x01000009,1,(408,132),encode_bgra(im.tobytes('raw','BGRA'))))==b''
   assert call(2,check+b'\1')==b'\1'
   freeze();bp(0x257eae);resume();failures=[]
   def show_list():
    try:
     for n in (6,7,8,9,10):assert call(*packet(n))==b''
    except BaseException as e:failures.append(repr(e))
   th=threading.Thread(target=show_list);th.start();assert g.recv(5) is not None,'native external decoder not reached'
   v=g.regs();assert v[15]==0x257eae
   assert g.mem(v[15],16)==code[v[15]-65536:v[15]-65536+16]
   dimensions=(struct.unpack('<I',g.mem(v[13]+0x28,4))[0],struct.unpack('<I',g.mem(v[13]+0x24,4))[0]);assert dimensions==(408,132),dimensions
   delivered=g.mem(v[0],408*132*4)
   (out/f'native-decoded-{i}.rgba').write_bytes(delivered)
   if delivered==im.tobytes():mapped=delivered;channel_order='RGBA'
   elif delivered==im.tobytes('raw','BGRA'):
    mapped=Image.frombytes('RGBA',(408,132),delivered,'raw','BGRA').tobytes();channel_order='BGRA converted to RGBA by host bridge'
   else:raise AssertionError('native decoded bytes differ from both source channel orders')
   (out/f'native-decoded-{i}.rgba').write_bytes(delivered)
   unbp(0x257eae);resume();th.join(5);assert not th.is_alive() and not failures,failures
   for n in (11,12):assert call(*packet(n))==b''
   freeze();bp(0x2981ee);resume();failures=[]
   def select_hud():
    try:exchange(bytes.fromhex('3101a1025c000000'))
    except BaseException as e:failures.append(repr(e))
   th=threading.Thread(target=select_hud);th.start();assert g.recv(5) is not None,'TestBmp binding not reached'
   v=g.regs();assert v[15]==0x2981ee
   name=g.text(struct.unpack('<I',g.mem(v[13]+0x10,4))[0],150);assert 'hud_TestBmp#0x5c_' in name
   handle=v[0];header=g.mem(handle,0x30);pixelptr,width,height=struct.unpack_from('<III',header,0x14);assert (width,height)==(408,132)
   original=g.mem(pixelptr,408*132*4)
   # Only bytes read from the native external decoder are supplied to TestBmp.
   writemem(pixelptr,mapped);assert g.mem(pixelptr,len(mapped))==mapped
   unbp(0x2981ee);resume();th.join(5);assert not th.is_alive() and not failures,failures
   matched=observe(f'bridged-external-{i}',im)
   records.append({'kind':'bridged-frame','frame':i,'native_decoded_sha256':hashlib.sha256(delivered).hexdigest(),'mapped_sha256':hashlib.sha256(mapped).hexdigest(),'channel_order':channel_order,'exact_fullarea_match':matched,'elapsed':time.monotonic()-started,'debugger_binding_required':True})
   assert matched,'externally decoded image did not render exactly'
   freeze();assert g.mem(handle+0x14,12)==header[0x14:0x20];writemem(pixelptr,original);resume();pixelptr=None;original=None
   exchange(bytes.fromhex('3102a102'));time.sleep(.3)
  for n in (13,14):assert call(*packet(n))==b''
  assert call(8,check)==b'';assert call(2,check+b'\1')==b'\0';allocated=False
  report['original_pixels_restored']=True

 except BaseException as e:
  report['error']=repr(e);raise
 finally:
  if g:
   try:
    freeze()
    for a in list(bps):unbp(a)
    if pixelptr and original:
     if g.mem(handle+0x14,12)!=header[0x14:0x20]:raise RuntimeError('bitmap lifetime ended; refusing stale restoration')
     writemem(pixelptr,original)
    resume()
   except Exception as e:report['debug_cleanup_error']=repr(e)
   g.k.close()
  if wire:
   try:
    if allocated:
     for n in (11,12,13,14):assert call(*packet(n))==b''
     assert call(8,struct.pack('>II',100,0x01000009))==b''
     assert call(2,struct.pack('>II',100,0x01000009)+b'\1')==b'\0'
   except Exception as e:report['resource_cleanup_error']=repr(e)
   wire.close()
  (out/'runtime-report.json').write_text(json.dumps(report,indent=2))
