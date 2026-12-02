"""Bounded exact008 wire decoder and event4f->151 native callback execution.
Synthetic input bytes are test vectors, not a legitimate warning or transport
admission proof. Native publication and notification are observed boundaries.
"""
import argparse,json,struct,sys,hashlib
from pathlib import Path
from unicorn.arm_const import *
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();code=a.image.read_bytes()
assert hashlib.sha256(code).hexdigest()==SHA,'Requires exact receiver008 image'
class Chain(Native):
 def __init__(self):
  super().__init__(code);self.u.mem_map(0x2300000,0x600000);self.events=[];self.notifications=[]
 def hook(self,u,pc,size,data):
  if pc==0x191178:
   signal=u.reg_read(UC_ARM_REG_R1);ptr=u.reg_read(UC_ARM_REG_R0)
   count=struct.unpack_from('<H',code,0x51cb5c+signal*2-65536)[0]
   self.events.append({'signal':signal,'bytes':bytes(u.mem_read(ptr,count)).hex()})
  elif pc==0x191180:self.notifications.append(u.reg_read(UC_ARM_REG_R0))
  else:return super().hook(u,pc,size,data)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
results=[]
for label,payload in [('zeros',bytes(66)),('pattern',bytes(range(66))),('ones',bytes([255])*66)]:
 n=Chain();src=0x3001000;dst=0x3002000;n.u.mem_write(src,payload)
 n.call(0x152a3b,dst,src)
 actual=bytes(n.u.mem_read(dst,66));expected=b''.join(payload[x:x+2][::-1] for x in range(0,16,2))+payload[16:]
 assert actual==expected,(label,actual.hex(),expected.hex())
 n.call(0x2c9329,0x4f,dst)
 assert len(n.events)==1 and n.events[0]['signal']==0x151,n.events
 assert bytes.fromhex(n.events[0]['bytes'])==expected[:64],n.events
 results.append({'case':label,'wire_bytes':payload.hex(),'native_bytes':actual.hex(),'published':n.events,'notifications':n.notifications})
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps({'scope':__doc__,'receiver_sha256':SHA,'results':results},indent=2)+'\n');print(json.dumps({'passed':[x['case'] for x in results],'output':str(a.output)}))
