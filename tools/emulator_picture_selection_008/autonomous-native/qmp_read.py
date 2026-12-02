"""Bounded, read-only QMP adapter for isolated-emulator evidence collection."""
import socket,json,time
from pathlib import Path
class QMP:
 def __init__(self,path,log):
  self.s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);self.s.settimeout(10);self.s.connect(str(path));self.f=self.s.makefile('rwb',buffering=0);self.log=Path(log);self.serial=0
  assert 'QMP' in json.loads(self.f.readline());self.call('qmp_capabilities',{})
 def call(self,command,args):
  assert command in ('qmp_capabilities','human-monitor-command','query-status')
  if command=='human-monitor-command':assert args['command-line'].startswith('pmemsave ') or args['command-line']=='info registers'
  self.serial+=1;req=dict(execute=command,arguments=args,id=self.serial);self.f.write(json.dumps(req).encode()+b'\n')
  while True:
   reply=json.loads(self.f.readline())
   if reply.get('id')==self.serial:break
  with self.log.open('a') as f:f.write(json.dumps({'monotonic':time.monotonic(),'request':req,'reply':reply})+'\n')
  if 'error' in reply:raise RuntimeError(reply['error'])
  return reply.get('return')
 def read(self,physical,length,path):
  path=Path(path).resolve();assert 0<length<=128*1024*1024
  result=self.call('human-monitor-command',{'command-line':f'pmemsave {physical:#x} {length:#x} "{path}"'})
  assert not result,result
  b=path.read_bytes();assert len(b)==length
  return b
 def close(self):self.f.close();self.s.close()
