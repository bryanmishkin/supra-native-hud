#!/usr/bin/env python3
from pathlib import Path
import sys,struct,hashlib,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
parser=argparse.ArgumentParser(description='Offline native diagnostic request routing; no vehicle I/O')
parser.add_argument('--images',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
root=args.images
code=(root/'5ffc-49800000.bin').read_bytes()
data=(root/'5ffc-4a450000.bin').read_bytes()
assert hashlib.sha256(code).hexdigest()==SHA
assert hashlib.sha256(data).hexdigest()=='bb8aa02a0523f1e1e68c0dbba9ce8e2e4ec9d73903e38c8d9ce27027088da996'
class Lab(Native):
 def __init__(self):
  self.trace=[];self.replies=[];super().__init__(code);self.u.mem_write(0xc60000,data);self.u.mem_map(0x2a77000,0x1000)
 def hook(self,u,a,s,d):
  if a in (0x153ecc,0x13e856,0x3b0e70,0x167a6,0x154f4e,0x1596f8):self.trace.append(hex(a))
  assert a not in (0x154f4e,0x1596f8),'unexpected graphics handler reached'
  if a == 0x13df88:
   reply=u.reg_read(UC_ARM_REG_R0)
   length=struct.unpack("<H",u.mem_read(reply+4,2))[0]
   self.replies.append(bytes(u.mem_read(self.word(reply+8),length)).hex())
  if a in (0x13df88,0x159dee,0x394860):
   u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,a,s,d)
rows=[]
for rid in (0xfe60,0xfe61,0xfe80,0xfe81):
 for suffix in (b'',b'imgviewHUD offline_uploaded_probe\0'):
  n=Lab();mode=n.word(0x13df08)
  assert n.u.mem_read(mode,1)==b'\1'
  raw=b'\x31\x01'+struct.pack('>H',rid)+suffix
  n.u.mem_write(0x3001000,raw);n.words(0x3002000,0x3001000)
  n.u.mem_write(0x3002004,struct.pack('<H',len(raw)))
  result=n.call(0x13dcf3,0x3002000)
  assert '0x167a6' not in n.trace
  assert n.replies == (['7f3111'] if rid in (0xfe60,0xfe61) else [])
  assert n.u.mem_read(mode,1)==b'\1'
  rows.append({'routine':hex(rid),'body_bytes':len(raw),'command_suffix':bool(suffix),'trace':n.trace,'return':result[0],'replies':n.replies})
report={'passed':True,'code_sha256':SHA,'mode_unmodified':1,'fixture':'Initialized data plus zero-initialized response storage at 0x2a77000; bounded allocator/TLS fixtures inherited from Native','cases':rows,'scope':'Native outer and inner diagnostic parsing with initialized mode unchanged. The ordinary routine dispatcher executes natively; only reply/log delivery is intercepted. FE80/81 reach the inner parser but do not reach command lookup; FE60/61 execute the ordinary routine handler. Does not establish Ethernet admission, live ECU behavior, or universal command unreachability. No register writes, graphics execution, or vehicle I/O.'}
args.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
