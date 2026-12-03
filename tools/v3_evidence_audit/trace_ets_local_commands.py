#!/usr/bin/env python3
"""Offline command-selection audit of the captured ETS client; no sockets opened.
Native branch decisions execute; callees are recorded and substituted except the original fixed test-data constructor.
This proves dispatcher selection only, not complete callee behavior.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_SP,UC_ARM_REG_PC,UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes()
assert hashlib.sha256(b).hexdigest()=='c65ad1aef5bb3ff4d063887fe236e99fd3cd3a6c88a55931bab0f5788a2fb740'
m=Cs(CS_ARCH_ARM,CS_MODE_THUMB);cache={}
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,0x100000);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x200000)
u.reg_write(UC_ARM_REG_C1_C0_2,0xf<<20);u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
rows=[];calls=[];steps=0;ended=False
regs=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]
def hook(uc,pc,size,data):
 global steps,ended
 steps+=1
 if pc==0x10962:ended=True;uc.emu_stop();return
 if pc not in cache:cache[pc]=next(m.disasm(b[pc-65536:pc-65536+4],pc),None)
 i=cache[pc]
 assert i is not None,hex(pc)
 if i.mnemonic in ('bl','blx'):
  assert i.op_str.startswith('#'),(hex(pc),i.op_str)
  calls.append({'site':hex(pc),'target':i.op_str,'args':[hex(uc.reg_read(r)) for r in regs]})
  if i.op_str=='#0x195e2':return  # Native fixed test-data constructor returns a real object.
  uc.reg_write(UC_ARM_REG_R0,1);uc.reg_write(UC_ARM_REG_PC,(pc+i.size)|1)
u.hook_add(UC_HOOK_CODE,hook)
for command in range(256):
 u.mem_write(0x9000000,bytes(0x200000));u.reg_write(UC_ARM_REG_SP,0x9080000);u.reg_write(UC_ARM_REG_R0,command)
 calls=[];steps=0;ended=False
 try:u.emu_start(0x109a7,0,count=200000)
 except Exception as exc:
  rows.append({'command':command,'calls':calls,'steps':steps,'returned_to_receive':False,'limitation':str(exc),'pc':hex(u.reg_read(UC_ARM_REG_PC))});continue
 rows.append({'command':command,'calls':calls,'steps':steps,'returned_to_receive':ended})
a.out.write_text(json.dumps({'image_sha256':hashlib.sha256(b).hexdigest(),'scope':'256 native command branches; calls substituted to return1 except original fixed-data constructor195e2. Fixture stack/BSS and enabled VFP; no socket activity, full service lifecycle or visible rendering.','commands':rows},indent=2))
assert len(rows)==256 and all(r['returned_to_receive'] for r in rows)
print('verified',len(rows),'commands; distinct call signatures',len({tuple(c['target'] for c in r['calls']) for r in rows}))
