#!/usr/bin/env python3
"""Run B005 cached-response callbacks with native copy routines and no substitutions.
Fixture memory checks data-flow direction, not live object initialization.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import *
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes()
assert hashlib.sha256(b).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
rows=[]
for entry in [0x41daee,0x41dc00,0x41dd00]:
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x400000)
 source=bytes((i*17+3)%256 for i in range(0x100000));u.mem_write(0x9000000,source)
 u.reg_write(UC_ARM_REG_R0,0x9000000);u.reg_write(UC_ARM_REG_R1,0x9100000);u.reg_write(UC_ARM_REG_SP,0x9380000);u.reg_write(UC_ARM_REG_LR,0x93f0001)
 writes=[];pcs=set()
 def hook(uc,access,address,size,value,data):
  assert 0x9100000<=address<0x9200000 or 0x9370000<=address<0x9380000,hex(address)
  if 0x9100000<=address<0x9200000:writes.append((address,size))
 def code(uc,pc,size,data):pcs.add(pc)
 u.hook_add(UC_HOOK_MEM_WRITE,hook);u.hook_add(UC_HOOK_CODE,code);u.emu_start(entry|1,0x93f0000,count=2000000)
 assert u.reg_read(UC_ARM_REG_PC)==0x93f0000
 assert bytes(u.mem_read(0x9000000,len(source)))==source
 rows.append({'entry':hex(entry),'returned':True,'result':u.reg_read(UC_ARM_REG_R0),'source_unchanged':True,'writes_only_response_and_stack':True,'response_write_operations':len(writes),'response_extent':hex(max(x+n for x,n in writes)-0x9100000),'unique_native_instruction_addresses':len(pcs),'native_memcpy_executed':0x39a968 in pcs})
a.out.write_text(json.dumps({'scope':__doc__,'results':rows},indent=2));print(json.dumps(rows))
