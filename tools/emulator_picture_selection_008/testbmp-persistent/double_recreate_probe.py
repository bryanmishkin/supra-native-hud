"""Explicit emulator runtime intervention: bitmap lifetime and native dirty path."""
import hashlib,json,socket,struct,sys,threading,time
from PIL import Image

def exercise(ctx):
 root,work,out,exchange,shot=(ctx[k] for k in ('root','work','out','exchange','shot'))
 sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
 sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from qgdb import G
 from verify_hud_perf_bitmap_008 import render
 class Debug(G):
  def __init__(self):
   self.k=socket.create_connection(('127.0.0.1',13347));self.k.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);self.buf=b'';self.bps=set();self.cmd('qSupported')
  def cmd(self,p):
   self.send(p);v=self.recv(5)
   if v is None:raise TimeoutError(p[:60])
   return v
  def stop(self):
   self.k.sendall(b'\x03');v=self.recv(.05)
   if v is None:v=self.cmd('?')
   assert v.startswith((b'T',b'S')),v
 scratch=0;buffers=[];g=Debug();bps=set();r={'scope':'Emulator-only pixel writes and debugger-directed native function calls with register restoration; no executable or asset-file changes. Not an external binding.','observations':[]};owned=None;widget=None
 def write(a,b):
  for i in range(0,len(b),1024):
   v=b[i:i+1024];assert g.cmd('M%x,%x:%s'%(a+i,len(v),v.hex()))==b'OK'
 def bp(a):assert g.cmd('Z1,%x,2'%a)==b'OK';bps.add(a)
 def unbp(a):assert g.cmd('z1,%x,2'%a)==b'OK';bps.remove(a)
 def snapshot(label,expected):
  time.sleep(1);shot(label)
  actual=Image.open(out/f'{label}-hud.png').convert('RGB').crop((36,54,444,186))
  x={'label':label,'matches_expected':actual.tobytes()==expected.convert('RGB').tobytes(),'sha256':hashlib.sha256(actual.tobytes()).hexdigest()};r['observations'].append(x);return x
 code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
 entry=0x2981ee
 def acquire():
  v=g.regs();assert v[15]==entry
  assert g.mem(entry,16)==code[entry-65536:entry-65536+16]
  h=v[0];header=g.mem(h,0x30);p,w,t=struct.unpack_from('<III',header,0x14);assert (w,t)==(408,132)
  return v,h,header,p,g.mem(p,w*t*4)
 try:
  g.stop();bp(entry);g.send('c');fail=[]
  def select():
   try:exchange(bytes.fromhex('3101a1025c000000'))
   except BaseException as e:fail.append(repr(e))
  th=threading.Thread(target=select);th.start();assert g.recv(5) is not None
  v,h,header,p,original=acquire();widget=v[5]
  r.update(widget=hex(widget),provider=hex(struct.unpack('<I',g.mem(widget+0x10,4))[0]),bitmap_handle=hex(h),pixel_pointer=hex(p),native_name=g.text(struct.unpack('<I',g.mem(v[13]+0x10,4))[0],150))
  a,b=render(0),render(1);a.save(out/'expected-a.png');b.save(out/'expected-b.png')
  write(p,a.tobytes());owned=(h,header,p,original)
  unbp(entry);g.send('c');th.join(5);assert not th.is_alive() and not fail,fail
  assert snapshot('bound-once-a',a)['matches_expected']
  g.stop();bp(0x297fe2);g.send('c');assert g.recv(5) is not None
  assert g.regs()[15]==0x297fe2 and g.regs()[0]==widget
  assert g.mem(h+0x14,12)==header[0x14:0x20]
  prop=struct.unpack('<I',g.mem(widget+0x24,4))[0];wrapper=struct.unpack('<I',g.mem(prop+0x34,4))[0]
  r['attached_image']={'property':hex(prop),'wrapper':hex(wrapper),'words':[hex(x) for x in struct.unpack('<11I',g.mem(wrapper,44))]}
  r['stable_binding_after_idle']=True;write(p,b.tobytes());r['in_place_bytes_verified']=g.mem(p,len(original))==b.tobytes();unbp(0x297fe2);g.send('c')
  snapshot('in-place-b-no-invalidation',b)
  # Recreate only the GPU image; keep the bitmap, wrapper and scene attached.
  def tick():
   g.stop();bp(0x297fe2);g.send('c');assert g.recv(5) is not None
   regs=g.regs();assert regs[15]==0x297fe2 and regs[0]==widget
   assert g.mem(0x297fe2,16)==code[0x297fe2-65536:0x297fe2-65536+16]
   assert g.mem(h+0x14,12)==header[0x14:0x20]
   return regs
  def call_stopped(target,args,regs):
   with (out/'calls.jsonl').open('a') as log:log.write(json.dumps({'target':hex(target),'args':[hex(x) for x in args],'phase':'enter','time':time.monotonic()})+'\n')
   saved=g.cmd('g');cpsr=g.cmd('p19')
   r['saved_register_packet_bytes']=len(saved)//2
   def reg(n,v):assert g.cmd('P%x=%s'%(n,struct.pack('<I',v).hex()))==b'OK'
   for n,arg in enumerate(args):reg(n,arg)
   reg(14,0x297fe3);reg(25,(regs[16]&~0x20)|(0x20 if target&1 else 0));reg(15,target&~1)
   g.send('c');hit=g.recv(10)
   if hit is None:
    g.stop();r['call_timeout']={'target':hex(target),'regs':[hex(x) for x in g.regs()]};raise RuntimeError('native call did not return within10 seconds')
   returned=g.regs();assert returned[15]==0x297fe2
   assert g.cmd('G'+saved.decode())==b'OK';assert g.cmd('P19='+cpsr.decode())==b'OK';assert g.regs()==regs
   with (out/'calls.jsonl').open('a') as log:log.write(json.dumps({'target':hex(target),'return':hex(returned[0]),'phase':'return','time':time.monotonic()})+'\n')
   return returned[0]
  def invoke(target,*args):
   return call_stopped(target,args,regs)
  def u32(addr):return struct.unpack('<I',g.mem(addr,4))[0]
  def put(addr,value):write(addr,struct.pack('<I',value))
  def continue_tick():unbp(0x297fe2);g.send('c')
  # Own references and GPU-use counts independently of the visible property.
  regs=tick();invoke(0x19fb75,widget)
  scratch=invoke(0x392cf8,16);assert scratch;write(scratch,b'\0'*16)
  put(scratch+8,wrapper);invoke(0x2141e3,scratch,scratch+8)
  assert invoke(0x366ce0,wrapper)==1
  name_b=invoke(0x298331,0x5d);assert name_b
  provider=u32(widget+0x10);h_b=invoke(0x2e9de4,provider,name_b);assert h_b and h_b!=h
  header_b=g.mem(h_b,0x34);p_b,w_b,t_b=struct.unpack_from('<III',header_b,0x14);assert (w_b,t_b)==(408,132)
  invoke(0x2e9dec,provider,name_b,0)
  wrapper_b=invoke(0x138640,0x2c);assert wrapper_b
  assert invoke(0x365a4c,wrapper_b)==wrapper_b
  assert invoke(0x365b48,wrapper_b,h_b,0x2976a1)==1
  put(scratch+8,wrapper_b);invoke(0x2141e3,scratch+4,scratch+8)
  write(p_b,b.tobytes());assert invoke(0x366ce0,wrapper_b)==1
  buffers=[{'h':h,'header':header,'p':p,'wrapper':wrapper,'owner':scratch}, {'h':h_b,'header':header_b,'p':p_b,'wrapper':wrapper_b,'owner':scratch+4}]
  r['double_buffers']=[{k:hex(v) for k,v in x.items() if k!='header'} for x in buffers]
  textures=[u32(x['wrapper']+0x20) for x in buffers];assert all(textures) and len(set(textures))==2
  r['gpu_handles']=[hex(x) for x in textures];continue_tick()
  from PIL import ImageDraw,ImageFont
  for i in range(32):
   inactive=buffers[(i+1)%2];im=render(i%2)
   draw=ImageDraw.Draw(im);draw.rectangle((20,45,220,95),fill=(0,0,0,255));draw.text((21,46),f'{4000+i*70:,}',font=ImageFont.load_default(size=48),fill=(95,95,95,255))
   draw.rectangle((144,116,300,131),fill=(0,0,0,255));draw.text((145,117),f'DOUBLE BUFFER {i:02d}',font=ImageFont.load_default(size=11),fill=(95,95,95,255));im.save(out/f'gpu-expected-{i}.png')
   regs=tick();invoke(0x19fb75,widget)
   r.setdefault('buffer_states',[]).append({'frame':i,'use_counts':[u32(x['wrapper']+0x10) for x in buffers],'refs':[u32(x['wrapper']+0x18) for x in buffers]})
   visible=u32(prop+0x34);assert visible!=inactive['wrapper'],'refusing active-buffer write'
   assert g.mem(inactive['h']+0x14,12)==inactive['header'][0x14:0x20]
   assert u32(inactive['wrapper']+0x24)==inactive['h']
   assert u32(inactive['wrapper']+0x10)==1,'inactive GPU resource still has a non-owned user'
   assert invoke(0x365ce0,inactive['wrapper'])==1
   write(inactive['p'],im.tobytes());assert g.mem(inactive['p'],408*132*4)==im.tobytes()
   updated=invoke(0x365bd0,inactive['wrapper']);assert updated==1
   textures[(i+1)%2]=u32(inactive['wrapper']+0x20)
   invoke(0x19fcfd,widget)
   invoke(0x2141e3,prop+0x34,inactive['owner'])
   vt=u32(prop+4);ready=invoke(u32(vt+0x74),prop)
   if not ready:invoke(u32(vt+0x64),prop)
   assert u32(prop+0x34)==inactive['wrapper'];continue_tick()
   observed=snapshot(f'gpu-update-{i}',im)
   r.setdefault('gpu_updates',[]).append({'frame':i,'native_return':updated,'bitmap':hex(inactive['h']),'pixels':hex(inactive['p']),'wrapper':hex(inactive['wrapper']),'texture':hex(textures[(i+1)%2]),'exact_pixels':observed['matches_expected'],'wrote_inactive_buffer':True})
   assert observed['matches_expected'],'double-buffer scene did not match source'
  # Restore the initial scene binding before relinquishing all private owners.
  regs=tick();invoke(0x19fb75,widget);invoke(0x19fcfd,widget);invoke(0x2141e3,prop+0x34,scratch)
  vt=u32(prop+4)
  if not invoke(u32(vt+0x74),prop):invoke(u32(vt+0x64),prop)
  continue_tick();time.sleep(1)
  regs=tick();invoke(0x19fb75,widget)
  for buf in buffers:assert invoke(0x366d38,buf['wrapper'])==1
  invoke(0x2141e3,scratch+4,scratch+12);invoke(0x2141e3,scratch,scratch+12)
  assert u32(scratch)==0 and u32(scratch+4)==0
  invoke(0x39310c,scratch);scratch=0
  write(p,original);owned=None;r['owned_resources_released']=True
  continue_tick()


 except BaseException as e:r['error']=repr(e);r['owned_resources_released']=False;raise
 finally:
  try:
   g.stop()
   for x in list(bps):unbp(x)
   bp(0x297fe2);g.send('c');assert g.recv(5) is not None
   assert g.regs()[15]==0x297fe2 and g.regs()[0]==widget
   unbp(0x297fe2)
   if owned:
    h,header,p,original=owned
    assert g.mem(h+0x14,12)==header[0x14:0x20],'refusing stale write'
    write(p,original)
   if widget:write(widget+0x1d,b'\0')
   g.send('c')
  except Exception as e:r['cleanup_error']=repr(e)
  g.k.close();(out/'persistent-report.json').write_text(json.dumps(r,indent=2))
