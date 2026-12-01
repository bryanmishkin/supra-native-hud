#!/usr/bin/env python3
from pathlib import Path
import sys,struct,json,hashlib,argparse
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_PC,UC_ARM_REG_LR
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_hud_asset_package_008 import Native,SHA
args=argparse.ArgumentParser(description='Isolated exact008 lane availability predicate; no network or vehicle operations.')
args.add_argument('--image',type=Path,required=True);args.add_argument('--output',type=Path,required=True)
a=args.parse_args();p=a.output;p.mkdir(parents=True,exist_ok=True);b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
ptr=struct.unpack_from('<I',b,0x2ccc7c-65536)[0]
rows=[]
for value in [0,0x40,0x80,0xc0]:
 n=Native(b);n.u.mem_map(0x2500000,0x100000);cfg=0x3008000;n.words(ptr+4,cfg);n.words(ptr+0x14,cfg+0x100);n.u.mem_write(cfg+0x25,bytes([value]));outputs={}
 def hook(u,a,z,d):
  if a==0x191178:
   outputs[hex(u.reg_read(UC_ARM_REG_R1))]=bytes(u.mem_read(u.reg_read(UC_ARM_REG_R0),1)).hex()
  elif a==0x191184:u.mem_write(u.reg_read(UC_ARM_REG_R0),b'\0')
  else:return
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 n.u.hook_add(UC_HOOK_CODE,hook);n.call(0x2ccb25,1,1)
 assert outputs['0x1db']==('01' if value&0x40 else '00')
 rows.append(dict(configuration_byte_25=hex(value),published=outputs))
report=dict(scope='Isolated native configuration-predicate fixture. Synthetic input data and mocked signal I/O; unchanged 008 instructions. Not external interface or full-render proof; no paired emulator or vehicle configuration change.',sha256=SHA,entry='0x2ccb24',configuration_pointer_table=hex(ptr),cases=rows)
(p/'availability-fixture.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
