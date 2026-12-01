#!/usr/bin/env python3
from pathlib import Path
import sys,json,hashlib,struct,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
parser=argparse.ArgumentParser(description='Offline speed-limit widget input proof; no vehicle operations')
parser.add_argument('--image',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
code=args.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
class Lab(Native):
 def __init__(self):
  super().__init__(code);self.bindings=[]
  self.u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);self.u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 def hook(self,u,a,size,data):
  if a==0x19e0b0:
   p=u.reg_read(UC_ARM_REG_R2);name=bytes(u.mem_read(p,100)).split(b'\0')[0].decode()
   self.bindings.append({'name':name,'offset':hex(u.reg_read(UC_ARM_REG_R3)-0x3001000)})
   u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,a,size,data)
n=Lab();widget=0x3001000;payload=0x3002000
n.call(0x2948c9,widget)
rows=[]
for mode,values in [(mode,v) for mode in (0,1) for v in [bytes(range(1,10)),bytes([0,10,20,30,40,50,60,70,80]),bytes([255]*9)]]:
 n.words(widget+0x70,mode)
 n.u.mem_write(payload,values)
 n.call(0x294b3b,widget,0x206,payload)
 fields=[struct.unpack('<f',n.u.mem_read(widget+o,4))[0] for o in [0x18,0x1c,0x20,0x24,0x28,0x2c,0x40,0x44,0x34]]
 assert fields==list(values)
 assert bytes(n.u.mem_read(widget+0x66,9))==values
 rows.append({'display_mode':mode,'input':list(values),'native_float_fields':fields})
n.u.mem_write(payload,struct.pack('<f',12.5));n.call(0x294b3b,widget,0x20a,payload)
assert struct.unpack('<f',n.u.mem_read(widget+0x30,4))[0]==12.5
report={'passed':True,'code_sha256':SHA,'callback':'0x294b3a','property_binding':'0x2948c8','bindings':n.bindings,'nine_byte_cases':rows,'float_case':12.5,'limits':'Native local widget callbacks with synthetic object, display modes 0 and 1 and intercepted property registration. No external transport, rendered pixels, live warning changes or arbitrary image path proved.'}
args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
