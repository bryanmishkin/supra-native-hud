"""Read native startup-call arguments/TLS without injecting calls or data."""
import json,socket,sys,time
from pathlib import Path

def observe(root,out):
 sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
 from qgdb import G
 class Debug(G):
  def __init__(self):
   self.k=socket.create_connection(('127.0.0.1',13347));self.k.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);self.buf=b'';self.bps=set();self.cmd('qSupported')
  def cmd(self,p):
   self.send(p);v=self.recv(5)
   if v is None:raise TimeoutError(p)
   return v
 deadline=time.monotonic()+15
 while True:
  try:g=Debug();break
  except OSError:
   if time.monotonic()>deadline:raise
   time.sleep(.1)
 rows=[];target=0x195ab2;stopped=True
 try:
  assert g.cmd('Z1,%x,2'%target)==b'OK'
  for _ in range(20):
   g.send('c');stopped=False;hit=g.recv(5)
   if hit is None:break
   stopped=True;r=g.regs();assert r[15]==target
   rows.append({'args':[hex(x) for x in r[:4]],'tls':hex(r[4]),'caller':hex(r[14]),'sp':hex(r[13])})
   # QEMU resumes onto the same breakpoint unless explicitly stepped over.
   assert g.cmd('z1,%x,2'%target)==b'OK'
   assert g.cmd('s').startswith((b'T',b'S'))
   assert g.cmd('Z1,%x,2'%target)==b'OK'
 finally:
  if not stopped:
   g.k.sendall(b'\x03');hit=g.recv(.2)
   if hit is None:g.cmd('?')
  assert g.cmd('z1,%x,2'%target)==b'OK';g.cmd('D');g.k.close()
  (out/'startup-caller-contexts.json').write_text(json.dumps({'scope':'Fresh unmodified paired emulator, entry breakpoints and register reads only; no native calls or data writes injected.','calls':rows},indent=2)+'\n')
