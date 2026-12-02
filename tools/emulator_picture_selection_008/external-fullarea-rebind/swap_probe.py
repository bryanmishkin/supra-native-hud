"""Drive stock selectors/resources; observe native swaps without guest data writes."""
import json,socket,struct,sys,threading,time,hashlib,os,subprocess

def exercise(ctx):
 root,work,out,exchange,shot=(ctx[k] for k in ('root','work','out','exchange','shot'))
 sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
 from qgdb import G
 class Debug(G):
  def __init__(self):
   self.k=socket.create_connection(('127.0.0.1',13347));self.k.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);self.buf=b'';self.bps=set();self.cmd('qSupported')
  def cmd(self,p):
   self.send(p);r=self.recv(5)
   if r is None:raise TimeoutError(p)
   return r
 g=Debug();points={0x2981ea:2,0x2981ee:2,0x365b48:4,0x2982d0:2,0x365cd8:4,0x365ce0:4,0x365d10:4};done=threading.Event();errors=[];events=[];known=set();phase={'name':'starting'}
 def word(a):return struct.unpack('<I',g.mem(a,4))[0]
 def setbp(pc,on):assert g.cmd('%s1,%x,%x'%('Z' if on else 'z',pc,points[pc]))==b'OK'
 def halt():
  g.k.sendall(b'\x03');reply=g.recv(.1)
  if reply is None:reply=g.cmd('?')
  assert reply.startswith((b'T',b'S'))
 halt()
 for p in points:setbp(p,True)
 def observer():
  running=False
  try:
   g.send('c');running=True
   while not done.is_set():
    stop=g.recv(.1)
    if stop is None:continue
    running=False;r=g.regs();pc=r[15];assert pc in points,hex(pc)
    e={'phase':phase['name'],'pc':hex(pc),'caller':hex(r[14]),'monotonic':time.monotonic()};keep=False
    if pc==0x2981ea:
     e.update(kind='factory_provider',provider=hex(r[7]),lookup=hex(r[2]),name=g.text(r[1],200));keep=True
    elif pc==0x2981ee:
     e.update(kind='factory_lookup',widget=hex(r[5]),bitmap=hex(r[0]),dimensions=[word(r[0]+0x18),word(r[0]+0x1c)],name=g.text(word(r[13]+0x10),200));keep=True
    elif pc==0x365b48 and (r[14]&~1) in (0x298248,0x257d1e,0x267f1c):
     known.add(r[0]);e.update(kind='bind',consumer='TestBmp' if (r[14]&~1)==0x298248 else 'guidance' if (r[14]&~1)==0x267f1c else 'list',wrapper=hex(r[0]),gpu=hex(word(r[0]+0x20)),bitmap=hex(r[1]),dimensions=[word(r[1]+0x18),word(r[1]+0x1c)]);keep=True
    elif pc==0x2982d0:
     prop=word(r[5]+0x24);e.update(kind='consumer_assigned',widget=hex(r[5]),wrapper=hex(word(prop+0x34)));keep=True
    elif pc==0x365cd8 and r[5] in known:
     e.update(kind='gpu_created',wrapper=hex(r[5]),gpu=hex(word(r[5]+0x20)),result=r[0]);keep=True
    elif pc==0x365ce0 and r[0] in known:
     e.update(kind='gpu_release_enter',wrapper=hex(r[0]),gpu=hex(word(r[0]+0x20)));keep=True
    elif pc==0x365d10 and r[5] in known:
     e.update(kind='gpu_release_return',wrapper=hex(r[5]),gpu=hex(word(r[5]+0x20)),result=r[0]);keep=True
    if keep and e.get('kind') in ('bind','factory_lookup'):
     ptr=int(e['bitmap'],16);w,h=e['dimensions']
     if 0<w<=408 and 0<h<=132:
      e['pixel_sha256']=hashlib.sha256(g.mem(word(ptr+0x14),w*h*4)).hexdigest()
    if keep:events.append(e)
    assert len(events)<5000
    setbp(pc,False);assert g.cmd('s').startswith((b'T',b'S'));setbp(pc,True)
    g.send('c');running=True
  except BaseException as e:errors.append(repr(e))
  finally:
   if running:
    halt()
   for p in points:setbp(p,False)
   g.cmd('D');g.k.close()
 th=threading.Thread(target=observer);th.start();cases=[]
 try:
  for i,selector in enumerate([0x5c,0x5c,0x5d,0x5d,0x5c,0x5d]*2):
   phase['name']=f'factory-{i:02d}';exchange(bytes([0x31,1,0xa1,2,selector,0,0,0]));time.sleep(1);shot(phase['name'])
   cases.append({'index':i,'selector':hex(selector),'hud_sha256':hashlib.sha256((out/(phase['name']+'-hud.png')).read_bytes()).hexdigest()})
  phase['name']='factory-stop';exchange(bytes.fromhex('3102a102'));time.sleep(3);shot('factory-cleared')
  phase['name']='external-list'
  phase['name']='external-fullarea-rebind'
  env=dict(os.environ,HUD_WORKSPACE=str(root),HUD_REPLAY_EVIDENCE=str(out),STOCK_SWAP_WORK=str(work))
  oldenv=os.environ.copy();os.environ.update(env)
  try:
   code=__import__('pathlib').Path(__file__).with_name('guidance_control.py').read_text()
   exec(compile(code,'guidance_control.py','exec'),{'exchange':exchange,'shot':shot,'phase':phase})
  finally:os.environ.clear();os.environ.update(oldenv)

 finally:
  done.set();th.join(10);assert not th.is_alive()
  (out/'stock-swap-observations.json').write_text(json.dumps({'scope':'Stock external selector and numeric image/model requests only. Debugger uses hardware breakpoints, stepping and memory/register reads; no calls, register writes, asset substitutions or guest data writes. Factory assets remain factory images. Full-size numeric custom images use Guidance with TestBmp replacement in both publication orders; no joined full-area custom route inferred.','cases':cases,'events':events,'observer_errors':errors},indent=2)+'\n')
 assert not errors,errors
