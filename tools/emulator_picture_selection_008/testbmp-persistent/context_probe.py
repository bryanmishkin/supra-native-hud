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
 g=Debug();bps=set();r={'scope':'Emulator-only pixel writes and debugger-directed native function calls with register restoration; no executable or asset-file changes. Not an external binding.','observations':[]};owned=None;widget=None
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
  def call_stopped(target,arg,regs):
   saved=g.cmd('g');cpsr=g.cmd('p19')
   r['saved_register_packet_bytes']=len(saved)//2
   def reg(n,v):assert g.cmd('P%x=%s'%(n,struct.pack('<I',v).hex()))==b'OK'
   reg(0,arg);reg(14,0x297fe3);reg(25,(regs[16]&~0x20)|(0x20 if target&1 else 0));reg(15,target&~1)
   g.send('c');hit=g.recv(10)
   if hit is None:
    g.stop();r['call_timeout']={'target':hex(target),'regs':[hex(x) for x in g.regs()]};raise RuntimeError('native call did not return within10 seconds')
   returned=g.regs();assert returned[15]==0x297fe2
   assert g.cmd('G'+saved.decode())==b'OK';assert g.cmd('P19='+cpsr.decode())==b'OK';assert g.regs()==regs
   return returned[0]
  def native_call(target,arg):
   regs=tick();result=call_stopped(target,arg,regs);unbp(0x297fe2);g.send('c');return result
  for i in range(12):
   im=render((i+1)%2);im.save(out/f'gpu-expected-{i}.png')
   regs=tick()
   assert struct.unpack('<I',g.mem(wrapper+0x24,4))[0]==h
   texture_before=struct.unpack('<I',g.mem(wrapper+0x20,4))[0]
   write(p,im.tobytes())
   call_stopped(0x19fb75,widget,regs)
   released=None;created=call_stopped(0x365d40,wrapper,regs);call_stopped(0x19fcfd,widget,regs)
   unbp(0x297fe2);g.send('c')
   observed=snapshot(f'gpu-update-{i}',im)
   regs=tick();texture=struct.unpack('<I',g.mem(wrapper+0x20,4))[0];assert texture
   assert struct.unpack('<I',g.mem(wrapper+0x24,4))[0]==h
   vt=struct.unpack('<I',g.mem(prop+4,4))[0];notify=struct.unpack('<I',g.mem(vt+0x64,4))[0];unbp(0x297fe2);g.send('c')
   if not observed['matches_expected']:
    notified=native_call(notify,prop);after_notify=snapshot(f'gpu-notify-{i}',im)
    r.setdefault('property_notifications',[]).append({'frame':i,'target':hex(notify),'exact_pixels':after_notify['matches_expected']})
   r.setdefault('gpu_updates',[]).append({'frame':i,'native_return':created,'release_return':released,'bitmap':hex(h),'pixels':hex(p),'wrapper':hex(wrapper),'texture':hex(texture),'previous_texture':hex(texture_before),'exact_pixels':observed['matches_expected']})
  r['native_gpu_upload_and_render_invalidation_without_scene_rebinding']=True


 except BaseException as e:r['error']=repr(e);raise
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
