#!/usr/bin/env python3
"""Bounded validator and branch selection for the alternative stock B005 service."""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R5,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes()
assert hashlib.sha256(b).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x100000)
accepted=[]
for method in range(65536):
 u.mem_write(0x9001002,struct.pack('<H',method));u.reg_write(UC_ARM_REG_R1,0x9001000);u.reg_write(UC_ARM_REG_LR,0x9000001);u.emu_start(0x41c327,0x9000000,count=100)
 assert u.reg_read(UC_ARM_REG_PC)==0x9000000
 if u.reg_read(UC_ARM_REG_R0):accepted.append(method)
assert accepted==[1,2,6,7,8,14]
targets={1:0x41af26,2:0x41b63c,6:0x41bf94,7:0x41b9e2,8:0x41bc3e,14:0x41b2fa}
for method,target in targets.items():
 u.mem_write(0x9001002,struct.pack('<H',method));u.reg_write(UC_ARM_REG_R5,0x9001000);u.reg_write(UC_ARM_REG_SP,0x9080000);u.emu_start(0x41c28b,target,count=100);assert u.reg_read(UC_ARM_REG_PC)==target
out={'sha256':hashlib.sha256(b).hexdigest(),'service':'b005','vtable':'0xc10074','validator':'0x41c326','dispatcher':'0x41aeac','ids_tested':65536,'accepted':accepted,'cases':{str(k):hex(v) for k,v in targets.items()},'scope':'Alternative platform service, not registered on tested Supra platform2. Native branch selection before body effects, not external ingress or image rendering.'}
a.out.write_text(json.dumps(out,indent=2));print(json.dumps(out))
