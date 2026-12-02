"""Initialized-runtime research, then separate external transport comparison.
Directed native calls are discovery only, never labeled external admission.
"""
import hashlib,json,socket,struct,sys,threading,time,os

def exercise(ctx):
 root,work,out,exchange,shot=(ctx[k] for k in ('root','work','out','exchange','shot'))
 sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
 sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from qgdb import G
 from verify_hud_asset_package_008 import make_package,NAME
 from PIL import Image
 class Debug(G):
  def __init__(self):
   self.k=socket.create_connection(('127.0.0.1',13347));self.k.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);self.buf=b'';self.bps=set();self.cmd('qSupported')
  def cmd(self,p):
   self.send(p);v=self.recv(5)
   if v is None:raise TimeoutError(p[:60])
   return v
  def stop(self):
   self.k.sendall(b'\x03');v=self.recv(.1)
   if v is None:v=self.cmd('?')
   assert v.startswith((b'T',b'S')),v
 g=Debug();bps=set();entry=int(os.environ.get('NAMED_RUNTIME_SCHEDULE','0x297fe2'),0);regs=None;block=0;registered=False;manager=owner=stream=0;wrapper=0;widget=None
 report={'scope':'Calls executed in initialized UI task with saved/restored full register packet. Host package writes and directed native calls are research, not external admission. External transport phase follows debugger detachment.','calls':[],'cases':[],'cleanup':False}
 def bp(a):assert g.cmd('Z1,%x,2'%a)==b'OK';bps.add(a)
 def unbp(a):assert g.cmd('z1,%x,2'%a)==b'OK';bps.remove(a)
 def write(a,b):
  for i in range(0,len(b),1024):
   v=b[i:i+1024];assert g.cmd('M%x,%x:%s'%(a+i,len(v),v.hex()))==b'OK'
 def u32(a):return struct.unpack('<I',g.mem(a,4))[0]
 def tick():
  nonlocal regs
  g.stop();bp(entry);g.send('c');assert g.recv(10) is not None
  regs=g.regs();assert regs[15]==entry
  for _ in range(32):
   if entry!=0x297fe2 or widget is None or regs[0]==widget:break
   unbp(entry);assert g.cmd('s').startswith((b'T',b'S'));bp(entry)
   g.send('c');assert g.recv(10) is not None;regs=g.regs()
  assert entry!=0x297fe2 or widget is None or regs[0]==widget
  return regs
 def resume():
  nonlocal regs
  unbp(entry);g.send('c');regs=None
 def invoke(target,*args):
  saved=g.cmd('g');cpsr=g.cmd('p19');record={'target':hex(target),'args':[hex(x) for x in args],'tls':hex(regs[4])};report['calls'].append(record)
  def reg(n,v):assert g.cmd('P%x=%s'%(n,struct.pack('<I',v).hex()))==b'OK'
  for n,v in enumerate(args):reg(n,v)
  reg(14,entry|1);reg(25,(regs[16]&~0x20)|(0x20 if target&1 else 0));reg(15,target&~1)
  trace=os.environ.get('NAMED_RUNTIME_TRACE_BIND')=='1' and target==0x2e48c0
  if trace:
   bp(0x365b48);bp(0x365b5c)
  g.send('c');hit=g.recv(10)
  while hit is not None and trace and g.regs()[15] in (0x365b48,0x365b5c):
   observed=g.regs();pc=observed[15]
   item={'pc':hex(pc),'r0':hex(observed[0]),'cpsr':hex(observed[16])}
   if pc==0x365b48:item.update(wrapper=hex(observed[0]),active_graphics_resource=hex(u32(observed[0]+0x20)),bitmap=hex(observed[1]))
   report.setdefault('native_bind_observations',[]).append(item)
   unbp(pc);assert g.cmd('s').startswith((b'T',b'S'));bp(pc)
   g.send('c');hit=g.recv(10)
  if trace:
   if hit is None:g.stop()
   unbp(0x365b48);unbp(0x365b5c)
  if hit is None:
   if not trace:g.stop()
   record['timeout_registers']=[hex(x) for x in g.regs()];raise RuntimeError('native call timeout')
  returned=g.regs();assert returned[15]==entry
  assert g.cmd('G'+saved.decode())==b'OK';assert g.cmd('P19='+cpsr.decode())==b'OK';assert g.regs()==regs
  record['return']=hex(returned[0]);record['return_r1']=hex(returned[1]);return returned[0]
 try:
  g.stop();bp(0x2981ee);fail=[]
  def select():
   try:exchange(bytes.fromhex('3101a1025c000000'))
   except BaseException as e:fail.append(repr(e))
  g.send('c');th=threading.Thread(target=select);th.start();assert g.recv(10) is not None
  selected=g.regs();assert selected[15]==0x2981ee
  factory_bitmap=selected[0];assert [u32(factory_bitmap+0x18),u32(factory_bitmap+0x1c)]==[408,132]
  widget=selected[5];factory_name=g.text(u32(selected[13]+0x10),200);report['selected_factory_name']=factory_name
  same_name=os.environ.get('NAMED_RUNTIME_SAME_NAME','1')=='1'
  if same_name:NAME=factory_name.encode()
  report['same_name_overlay']=same_name;unbp(0x2981ee);g.send('c');th.join(10);assert not th.is_alive() and not fail
  time.sleep(2);tick()
  report['factory_bitmap']=hex(factory_bitmap)
  provider=u32(widget+0x10);manager=0xd12a80;owner=u32(manager+4)
  report.update(widget=hex(widget),provider=hex(provider),manager=hex(manager),owner=hex(owner),native_tls=hex(regs[4]))
  assert owner and regs[4] and provider
  block=invoke(0x392cf8,0x10000);assert block
  stream=block;name=block+0x100;typed=block+0x200;output=block+0x300;package_address=block+0x1000
  write(block,b'\0'*0x1000);write(name,NAME+b'\0');write(typed,b'/Bitmap:'+NAME+b'\0')
  def package_for(variant):
   package,raw,pixels=make_package(variant);package=bytearray(package)
   pool=NAME+b'\0float\0';assert len(pool)<0xd8
   package[0x228:0x228+len(pool)]=pool
   struct.pack_into('<I',package,0x220,len(pool));struct.pack_into('<I',package,0x70,6+len(NAME)+1)
   return bytes(package),pixels
  report['initial_provider_queue']=[hex(u32(provider+i)) for i in (0,4,8)]
  report['manager_flags']=hex(u32(manager));report['initial_package_count']=u32(manager+8)
  prop=u32(widget+0x24);saved_owner=block+0x308;zero=block+0x304
  invoke(0x2141e3,saved_owner,prop+0x34)
  for variant in range(8):
   if registered:
    invoke(0x2e5c88,manager,owner,stream);registered=False
   package,pixels=package_for(variant%2);assert len(package)<0xf000
   write(package_address,package);invoke(0x2fa718,stream,package_address)
   invoke(0x2e5bf8,manager,owner,stream);registered=True
   assert u32(manager+8)==report['initial_package_count']+1
   notification=os.environ.get('NAMED_RUNTIME_APP_NOTIFY','0')
   if notification in ('1','nonblocking') and variant>0:
    invoke(0x195ab3,1,0)
    if notification=='1':assert invoke(0x195ab3,0,1)==1
   payload=invoke(0x2e5b10,manager,3,name);descriptor=int(report['calls'][-1]['return_r1'],16)
   assert payload and descriptor
   lookup_hash=hashlib.sha256(g.mem(payload+48,408*132*4)).hexdigest()
   report.setdefault('package_lookups',[]).append({'frame':variant,'rgba_sha256':lookup_hash,'matches_replacement':lookup_hash==hashlib.sha256(pixels).hexdigest()})
   invoke(0x2e5bc8,manager,0,payload,descriptor)
   if variant==0:
    if not same_name:
     # Let package notifications settle before the one research-only binding.
     resume();time.sleep(2);entry=0x297fe2;tick()
     assert invoke(0x302ed8,output,typed,provider)==1
     wrapper=u32(output);assert wrapper
     invoke(0x2e48c0,provider,0)
     invoke(0x19fb75,widget);invoke(0x19fcfd,widget)
     invoke(0x2141e3,prop+0x34,output);vt=u32(prop+4)
     if not invoke(u32(vt+0x74),prop):invoke(u32(vt+0x64),prop)
     assert u32(prop+0x34)==wrapper
    wrapper=u32(prop+0x34)
    report['initial_loaded_wrapper']={'address':hex(wrapper),'words':[hex(u32(wrapper+i)) for i in range(0,44,4)]}
   if variant>0 and os.environ.get('NAMED_RUNTIME_REQUEUE')=='1':
    # Positive control only: explicitly recreate the native pending reload.
    # This is not automatic package notification or external admission.
    invoke(0x2e9dec,provider,name,1)
    write(block+0x320,struct.pack('<II',name,provider))
    invoke(0x306aa0,wrapper,block+0x320)
    if os.environ.get('NAMED_RUNTIME_DISPATCH')=='1':invoke(0x2e48c0,provider,0)
   # Let the real application loop advance; no focus or STOP cycling.
   resume();time.sleep(2);shot('retained-%02d'%variant);entry=int(os.environ.get('NAMED_RUNTIME_SCHEDULE','0x297fe2'),0);tick()
   actual=Image.open(out/('retained-%02d-hud.png'%variant)).convert('RGB').crop((36,54,444,186))
   expected=Image.frombytes('RGBA',(408,132),pixels).convert('RGB');expected.save(out/('expected-%02d.png'%variant))
   observed_wrapper=u32(prop+0x34)
   report['cases'].append({'frame':variant,'variant':variant%2,'initial_wrapper':hex(wrapper),'retained_wrapper':hex(wrapper),'scene_wrapper':hex(observed_wrapper),'wrapper_bitmap':hex(u32(wrapper+0x24)),'exact_rendered_pixels':actual.tobytes()==expected.tobytes(),'actual_sha256':hashlib.sha256(actual.tobytes()).hexdigest(),'expected_sha256':hashlib.sha256(expected.tobytes()).hexdigest(),'directed_reload_after_replacement':variant>0 and os.environ.get('NAMED_RUNTIME_REQUEUE')=='1','provider_queue':[hex(u32(provider+i)) for i in (0,4,8)],'widget_control_bytes':g.mem(widget+0x18,6).hex()})
   (out/'native-context-progress.json').write_text(json.dumps(report,indent=2)+'\n')
  invoke(0x19fb75,widget);invoke(0x19fcfd,widget);invoke(0x2141e3,prop+0x34,saved_owner)
  vt=u32(prop+4)
  if not invoke(u32(vt+0x74),prop):invoke(u32(vt+0x64),prop)
  resume();time.sleep(1);tick()
  invoke(0x2141e3,output,zero);wrapper=0
  invoke(0x2141e3,saved_owner,zero)
  invoke(0x2e9dec,provider,name,1)
  invoke(0x2e5c88,manager,owner,stream);registered=False
  report['final_package_count']=u32(manager+8)
  report['directed_requeue_positive_control']=os.environ.get('NAMED_RUNTIME_REQUEUE')=='1'
  report['application_reload_notification']=os.environ.get('NAMED_RUNTIME_APP_NOTIFY','0')
  report['tested_route']=('Existing stock selector, same-name package overlay; registration/removal only, no directed binding or reload.' if same_name else 'Unique named package with one directed scene binding; subsequent replacement tests have no directed reload, binding or invalidation.')
  if report['directed_requeue_positive_control']:report['tested_route']='Explicit native pending-image requeue after each package replacement; internal positive control, not automatic refresh or external admission.'
  assert report['final_package_count']==report['initial_package_count']
  report['final_provider_queue']=[hex(u32(provider+i)) for i in (0,4,8)]
  report['pending_queue_restored']=report['final_provider_queue']==report['initial_provider_queue']
  report['directed_queue_dispatch']=os.environ.get('NAMED_RUNTIME_DISPATCH')=='1'
  invoke(0x39310c,block);block=0;report['cleanup']=report['pending_queue_restored'];resume()
 finally:
  try:
   if regs is None:g.stop()
   for a in list(bps):unbp(a)
   g.cmd('D')
  finally:
   g.k.close();(out/'native-context.json').write_text(json.dumps(report,indent=2)+'\n')
 exchange(bytes.fromhex('3102a102'));time.sleep(4);shot('native-context-cleared')
 # Stock external protocol receives all image data in the separate comparison.
 sys.path.insert(0,str(root/'work/supra-native-hud/tools/emulator_picture_selection_008/external-generic-binding'))
 from external_client import exercise as external_exercise
 if os.environ.get('NAMED_RUNTIME_SKIP_EXTERNAL')!='1':external_exercise(ctx)
