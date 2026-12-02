"""Exact008 descriptor dispatch and generated producer with explicit input/cache boundaries.
Executes1426f0->1402f2->152a3a and146246->15c1a8/1427b8->3fdc66;
input store/get and publication/logging are intercepted. Not live SPI admission.
"""
import argparse,json,sys,struct,hashlib
from pathlib import Path
from unicorn.arm_const import *
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--capture-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();r=json.loads(a.capture_report.read_text())
assert hashlib.sha256(b).hexdigest()==SHA,'Requires exact receiver008 image'
class Admit(Native):
 def __init__(self):
  super().__init__(b);self.u.mem_map(0x1100000,0x100000);self.u.mem_map(0x2300000,0x600000);self.stored=None;self.events=[]
  enable=struct.unpack_from('<I',b,0x14272c-65536)[0];self.u.mem_write(enable,b'\1');self.u.mem_write(0x11526f1,b'\1')
 def hook(self,u,pc,size,data):
  if pc==0x142388:
   assert u.reg_read(UC_ARM_REG_R0)==0x1f and u.reg_read(UC_ARM_REG_R1)==0
   self.stored=bytes(u.mem_read(u.reg_read(UC_ARM_REG_R2),66));self.status=u.reg_read(UC_ARM_REG_R3)
  elif pc==0x142554:
   assert u.reg_read(UC_ARM_REG_R0)==0x1f and u.reg_read(UC_ARM_REG_R1)==0
   u.mem_write(u.reg_read(UC_ARM_REG_R2),self.stored);u.reg_write(UC_ARM_REG_R0,0)
  elif pc==0x191178:self.events.append({'signal':u.reg_read(UC_ARM_REG_R1),'bytes':bytes(u.mem_read(u.reg_read(UC_ARM_REG_R0),66)).hex()})
  elif pc not in (0x159dee,0x2de392):return super().hook(u,pc,size,data)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
n=Admit();results=[]
for ix in [0,1,5,0,19]:
 payload=bytes.fromhex(r['warning_records'][ix]['wire_payload']);n.u.mem_write(0x3001000,payload);n.call(0x1426f1,0x62,0x3001000,67)
 expected=b''.join(payload[i:i+2][::-1] for i in range(0,16,2))+payload[16:66];assert n.stored==expected and n.status==payload[66]
 n.call(0x146247);assert n.events[-1]['signal']==0x4f and bytes.fromhex(n.events[-1]['bytes'])==expected
 results.append({'capture_record':ix,'id':int.from_bytes(expected[:2],'little'),'status':n.status,'published':n.events[-1]})
a.output.write_text(json.dumps({'scope':__doc__,'sha256':SHA,'results':results},indent=2)+'\n');print(json.dumps({'passed':len(results),'ids':[x['id'] for x in results]}))
