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
 g=None;wire=None;allocated=False;pixelptr=None;original=None;records=[];seq=0;bps=set();report={'scope':'Isolated emulator. Stock upload phase has read-only debugger observation. Subsequent pixel mutations are explicit debugger fixtures, NOT external stock-interface delivery.','records':records}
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
  g=Debug(13347);freeze()
  entry=0x2981ee
  code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
  report['breakpoint_bytes']=g.mem(entry,16).hex()
  bp(entry);resume();time.sleep(1)
  failures=[]
  def trigger():
   try:exchange(bytes.fromhex('3101a1025c000000'))
   except BaseException as e:failures.append(repr(e))
  th=threading.Thread(target=trigger);th.start()
  hit=g.recv(10)
  if hit is None:
   shot('no-hit-active');freeze();report['no_hit_regs']=[hex(x) for x in g.regs()];resume()
   raise RuntimeError('TestBmp post-lookup breakpoint not reached')
  v=g.regs();report['hit_registers']=[hex(x) for x in v];assert v[15]==entry
  assert g.mem(entry,16)==code[entry-65536:entry-65536+16], 'runtime code identity mismatch'
  nameptr=struct.unpack('<I',g.mem(v[13]+0x10,4))[0];name=g.text(nameptr,150)
  assert 'hud_TestBmp#0x5c_' in name,name
  ret=entry;handle=v[0];header=g.mem(handle,0x30);pixelptr,width,height=struct.unpack_from('<III',header,0x14);assert (width,height)==(408,132)
  original=g.mem(pixelptr,408*132*4)
  expectedA=Image.open(out.parent/'expected-0.png').convert('RGBA');expectedB=Image.open(out.parent/'expected-1.png').convert('RGBA')
  assert original==expectedA.tobytes(), 'native pixel buffer differs from source'
  report.update(handle=hex(handle),pixel_pointer=hex(pixelptr),name=name,original_rgba_sha256=hashlib.sha256(original).hexdigest())
  unbp(ret);resume();th.join(6);assert not th.is_alive() and not failures,failures
  assert observe('native-a',expectedA)
  ports=json.loads((work/'supra-mid/run/ports.json').read_text());wire=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=5);wire.settimeout(5)
  r=call(1,ric_string('BMW.IC.List')+ric_string('ICListController')+ric_string('')+struct.pack('>III',3,3,1));assert r[:4]==struct.pack('>I',100)
  check=struct.pack('>II',100,0x01000009)
  assert call(2,check+b'\1')==b'\0'
  for i in range(4):
   im=expectedB if i%2==0 else expectedA
   allocated=True;assert call(3,encode_bitmap_body(100,0x01000009,1,(408,132),encode_bgra(im.tobytes('raw','BGRA'))))==b''
   assert call(2,check+b'\1')==b'\1';assert call(4,struct.pack('>I',100))==b''
   observe(f'stock-upload-{i}',im)
   freeze();same=g.mem(pixelptr,len(original))==original;resume();records.append({'kind':'stock-buffer','iteration':i,'testbmp_buffer_unchanged':same})
  assert call(8,check)==b'';assert call(2,check+b'\1')==b'\0';allocated=False
  wire.close();wire=None
  # Fresh native image creation separates redraw invalidation from delivery.
  for i in range(12):
   im=expectedA.copy();draw=ImageDraw.Draw(im)
   draw.rectangle((20,45,220,95),fill=(0,0,0,255));draw.text((21,46),f'{4700+i*100:,}',font=ImageFont.load_default(size=48),fill=(95,95,95,255))
   draw.rectangle((144,116,260,131),fill=(0,0,0,255));draw.text((145,117),f'LIVE FIXTURE {i}',font=ImageFont.load_default(size=11),fill=(95,95,95,255))
   im.save(out/f'expected-runtime-{i}.png')
   exchange(bytes.fromhex('3101a1025d000000'));time.sleep(.25)
   # The previous image can be freed by selection: never reuse its pointer.
   pixelptr=None;original=None
   freeze();bp(entry);resume();started=time.monotonic()
   failures=[];th=threading.Thread(target=trigger);th.start()
   assert g.recv(5) is not None, 'fresh binding not reached'
   v=g.regs();assert v[15]==entry
   handle=v[0];header=g.mem(handle,0x30);pixelptr,width,height=struct.unpack_from('<III',header,0x14);assert (width,height)==(408,132)
   original=g.mem(pixelptr,408*132*4)
   writemem(pixelptr,im.tobytes());assert g.mem(pixelptr,len(original))==im.tobytes()
   unbp(entry);resume();th.join(5);assert not th.is_alive() and not failures,failures
   matched=observe(f'fresh-bind-{i}',im)
   records.append({'kind':'runtime-write','iteration':i,'seconds':time.monotonic()-started,'fresh_binding_exact_match':matched,'injected_before_native_image_creation':True})
   assert matched, 'fresh bitmap not rendered exactly'
   freeze();assert g.mem(handle+0x14,12)==header[0x14:0x20];writemem(pixelptr,original);resume()
   pixelptr=None;original=None
  report['original_pixels_restored']=True

 except BaseException as e:
  report['error']=repr(e);raise
 finally:
  if wire:
   try:
    if allocated:assert call(8,struct.pack('>II',100,0x01000009))==b''
   except Exception as e:report['resource_cleanup_error']=repr(e)
   wire.close()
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
  (out/'runtime-report.json').write_text(json.dumps(report,indent=2))
