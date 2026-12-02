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
  g.stop();assert g.mem(h+0x14,12)==header[0x14:0x20]
  prop=struct.unpack('<I',g.mem(widget+0x24,4))[0];wrapper=struct.unpack('<I',g.mem(prop+0x34,4))[0]
  r['attached_image']={'property':hex(prop),'wrapper':hex(wrapper),'words':[hex(x) for x in struct.unpack('<11I',g.mem(wrapper,44))]}
  r['stable_binding_after_idle']=True;write(p,b.tobytes());r['in_place_bytes_verified']=g.mem(p,len(original))==b.tobytes();g.send('c')
  snapshot('in-place-b-no-invalidation',b)
  # Call existing native GPU upload routine at the widget's normal tick boundary.
  # This is debugger-directed execution, NOT an external command or deployed bridge.
  for i in range(12):
   im=render(i%2);im.save(out/f'gpu-expected-{i}.png')
   g.stop();bp(0x297fe2);g.send('c');assert g.recv(5) is not None
   regs=g.regs();assert regs[15]==0x297fe2 and regs[0]==widget
   assert g.mem(h+0x14,12)==header[0x14:0x20]
   assert struct.unpack('<I',g.mem(wrapper+0x24,4))[0]==h
   texture=struct.unpack('<I',g.mem(wrapper+0x20,4))[0];assert texture
   assert g.mem(0x365d40,16)==code[0x365d40-65536:0x365d40-65536+16]
   write(p,im.tobytes());saved=g.cmd('g');cpsr=g.cmd('p19')
   def reg(n,v):assert g.cmd('P%x=%s'%(n,struct.pack('<I',v).hex()))==b'OK'
   reg(0,wrapper);reg(14,0x297fe3);reg(25,regs[16]&~0x20);reg(15,0x365d40)
   g.send('c');assert g.recv(5) is not None,'native GPU upload did not return'
   returned=g.regs();assert returned[15]==0x297fe2
   rc=returned[0]
   assert g.cmd('G'+saved.decode())==b'OK'
   assert g.cmd('P19='+cpsr.decode())==b'OK'
   assert g.regs()==regs,'register restore mismatch'
   assert struct.unpack('<I',g.mem(wrapper+0x20,4))[0]==texture
   unbp(0x297fe2);g.send('c')
   observed=snapshot(f'gpu-update-{i}',im)
   if not observed['matches_expected']:
    # Property state preparation is a separate candidate, not proven render invalidation.
    g.stop();bp(0x297fe2);g.send('c');assert g.recv(5) is not None
    regs=g.regs();assert regs[15]==0x297fe2 and regs[0]==widget
    vt=struct.unpack('<I',g.mem(prop+4,4))[0];notify=struct.unpack('<I',g.mem(vt+0x64,4))[0]
    assert 0x10000 <= (notify&~1) < 0xc00000
    saved=g.cmd('g');cpsr=g.cmd('p19')
    reg(0,prop);reg(14,0x297fe3);reg(25,(regs[16]&~0x20)|(0x20 if notify&1 else 0));reg(15,notify&~1)
    g.send('c');assert g.recv(5) is not None;assert g.regs()[15]==0x297fe2
    assert g.cmd('G'+saved.decode())==b'OK';assert g.cmd('P19='+cpsr.decode())==b'OK';assert g.regs()==regs
    unbp(0x297fe2);g.send('c');after_notify=snapshot(f'gpu-notify-{i}',im)
    r.setdefault('property_notifications',[]).append({'frame':i,'target':hex(notify),'exact_pixels':after_notify['matches_expected']})
   r.setdefault('gpu_updates',[]).append({'frame':i,'native_return':rc,'bitmap':hex(h),'pixels':hex(p),'wrapper':hex(wrapper),'texture':hex(texture),'exact_pixels':observed['matches_expected']})
  r['native_gpu_update_without_focus_or_stop']=True

 except BaseException as e:r['error']=repr(e);raise
 finally:
  try:
   g.stop()
   for x in list(bps):unbp(x)
   if owned:
    h,header,p,original=owned
    assert g.mem(h+0x14,12)==header[0x14:0x20],'refusing stale write'
    write(p,original)
   if widget:write(widget+0x1d,b'\0')
   g.send('c')
  except Exception as e:r['cleanup_error']=repr(e)
  g.k.close();(out/'persistent-report.json').write_text(json.dumps(r,indent=2))
