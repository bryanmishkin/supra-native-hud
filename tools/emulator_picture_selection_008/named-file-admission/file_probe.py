"""Initialized-runtime native filesystem availability research.
Directed native calls are discovery only, never labeled external admission.
"""
import json,socket,struct,sys

def exercise(ctx):
 root,work,out,exchange,shot=(ctx[k] for k in ('root','work','out','exchange','shot'))
 sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
 sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from qgdb import G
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
 g=Debug();bps=set();entry=0x19c588;regs=None;block=0
 report={'scope':'Directed native filesystem discovery; not external admission.','calls':[],'cases':[],'cleanup':False}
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
  return regs
 def resume():
  nonlocal regs
  unbp(entry);g.send('c');regs=None
 def invoke(target,*args):
  saved=g.cmd('g');cpsr=g.cmd('p19');record={'target':hex(target),'args':[hex(x) for x in args],'tls':hex(regs[4])};report['calls'].append(record)
  def reg(n,v):assert g.cmd('P%x=%s'%(n,struct.pack('<I',v).hex()))==b'OK'
  for n,v in enumerate(args):reg(n,v)
  reg(14,entry|1);reg(25,(regs[16]&~0x20)|(0x20 if target&1 else 0));reg(15,target&~1)
  trace=target==0x395348
  if trace:
   bp(0x1df46);bp(0x1df70);bp(0x1e036)
  g.send('c');hit=g.recv(10)
  while hit is not None and trace and g.regs()[15] in (0x1df46,0x1df70,0x1e036):
   observed=g.regs();pc=observed[15]
   item={'pc':hex(pc),'r0':hex(observed[0]),'cpsr':hex(observed[16])}
   item['args']=[hex(x) for x in observed[:4]]
   if pc==0x1df46:item['path']=g.text(observed[0],200)
   report.setdefault('filesystem_observations',[]).append(item)
   unbp(pc);assert g.cmd('s').startswith((b'T',b'S'));bp(pc)
   g.send('c');hit=g.recv(10)
  if trace:
   if hit is None:g.stop()
   unbp(0x1df46);unbp(0x1df70);unbp(0x1e036)
  if hit is None:
   if not trace:g.stop()
   record['timeout_registers']=[hex(x) for x in g.regs()];raise RuntimeError('native call timeout')
  returned=g.regs();assert returned[15]==entry
  assert g.cmd('G'+saved.decode())==b'OK';assert g.cmd('P19='+cpsr.decode())==b'OK';assert g.regs()==regs
  record['return']=hex(returned[0]);record['return_r1']=hex(returned[1]);return returned[0]
 try:
  tick()
  report['scope']='Directed read-only native fopen discovery in the initialized paired receiver. Debugger allocates owned scratch strings and saves/restores registers; not an external file-transfer or package-admission proof. No package registration or asset/image binding is performed.'
  report['filesystem_table']=hex(u32(0x29e9b6c))
  report['fopen_pointer']=hex(u32(0xcc9a3c))
  report['vfs_client_pointer']=hex(u32(0xccae28))
  block=invoke(0x392cf8,4096);assert block
  write(block+0x200,b'rb\0')
  for name in ('/tmp/supra-v3-provider-probe.ce51','Asset_Target_part_init.bin'):
   write(block,name.encode()+b'\0')
   handle=invoke(0x395348,block,block+0x200)
   report['cases'].append({'path':name,'handle':hex(handle)})
   if handle:invoke(0x395a58,handle)
  invoke(0x13866c,block);block=0;report['cleanup']=True
  resume();g.stop();g.cmd('D')
 finally:
  report['owned_scratch_remaining']=hex(block)
  (out/'file-admission-probe.json').write_text(json.dumps(report,indent=2)+'\n')
  g.k.close()
