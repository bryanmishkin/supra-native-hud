"""Observe initialized service globals without calling or writing receiver code."""
import sys,socket,json,struct,os

def exercise(ctx):
 sys.path.insert(0,str(ctx['root']/'work/hmiemu-reference/hmiemu/run'))
 from qgdb import G
 class Debug(G):
  def __init__(self):
   self.k=socket.create_connection(('127.0.0.1',13347));self.buf=b'';self.bps=set();self.cmd('qSupported')
  def cmd(self,p):
   self.send(p);r=self.recv(5)
   if r is None:raise TimeoutError(p)
   return r
 g=Debug();report={'scope':'Read-only post-boot debugger observation. Read-only main-loop breakpoint establishes the application address space. No native calls, register changes or memory writes. Does not prove external admission.','reads':[]}
 def words(address,count):
  try:
   b=g.mem(address,count*4);values=struct.unpack('<'+'I'*count,b);report['reads'].append({'address':hex(address),'values':[hex(v) for v in values]});return values
  except Exception as e:report['reads'].append({'address':hex(address),'error':repr(e)});return ()
 try:
  g.k.sendall(b'\x03');r=g.recv(.1)
  if r is None:r=g.cmd('?')
  assert r.startswith((b'T',b'S')),r
  assert g.cmd('Z1,19c588,2')==b'OK'
  g.send('c');hit=g.recv(10);assert hit is not None
  assert g.regs()[15]==0x19c588
  assert g.cmd('z1,19c588,2')==b'OK'
  report['pc']=hex(g.regs()[15]);words(0xc56178,1);words(0xd1844c,1)
  context=words(0xccae28,1)
  if context and context[0]:words(context[0],4)
  words(0x40b15920+0x440,1);words(0x40b15920+0x43c,1);words(0x40b15920+0xbc,4)
  if os.environ.get('OBSERVE_SERVICE_REGISTRY')=='1':
   vector,count,capacity=words(0xe9f248+0x20,3)
   assert 0<count<=capacity<=32
   report['service_registry']={'manager':'0xe9f248','vector':hex(vector),'count':count,'capacity':capacity,'services':[]}
   for ptr in words(vector,count):
    data=g.mem(ptr+4,6);sid,instance,major,minor=struct.unpack('<HHBB',data)
    report['service_registry']['services'].append({'object':hex(ptr),'service':hex(sid),'instance':instance,'major':major,'minor':minor})

  assert g.cmd('D')==b'OK';report['detached']=True
 finally:
  (ctx['out']/'service-state.json').write_text(json.dumps(report,indent=2)+'\n');g.k.close()
