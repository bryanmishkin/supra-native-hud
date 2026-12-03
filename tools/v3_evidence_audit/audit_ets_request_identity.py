#!/usr/bin/env python3
"""Execute stock ETS request setup and header stores offline, without networking.
Only descriptor lookup and request-ID allocation are substituted before the
header constructor. Stops before validation/transport. Not a live service test.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import *
p=argparse.ArgumentParser(); p.add_argument('--image',type=Path,required=True);p.add_argument('--commands',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();digest=hashlib.sha256(b).hexdigest();assert digest=='c65ad1aef5bb3ff4d063887fe236e99fd3cd3a6c88a55931bab0f5788a2fb740'
commands=json.loads(a.commands.read_text())['commands']
targets=sorted({int(c['target'].lstrip('#'),16) for row in commands for c in row['calls']})
requests=[t for t in targets if 0x17c24<=t<=0x23baa and t not in (0x195ce,0x195e2)]
m=Cs(CS_ARCH_ARM,CS_MODE_THUMB);rows=[]
for target in requests:
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,0x100000);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x200000)
 u.reg_write(UC_ARM_REG_SP,0x9080000)
 u.mem_write(0x9080000,struct.pack('<I',0x9010000)*32)  # Fixture stack-passed descriptors.
 for r in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]:u.reg_write(r,0x9010000)
 row={'entry':hex(target),'substitutions':[]};header=[None]
 def hook(uc,pc,size,data):
  if pc==0x16d96:
   header[0]=uc.reg_read(UC_ARM_REG_R0);row['service']=uc.reg_read(UC_ARM_REG_R1);row['method']=uc.reg_read(UC_ARM_REG_R2)
  if pc==0x16dc6:
   raw=bytes(uc.mem_read(header[0],0x15));row['stored_header']=raw.hex();row['stored_service'],row['stored_method']=struct.unpack('<HH',raw[:4]);uc.emu_stop();return
  ins=next(m.disasm(b[pc-65536:pc-65536+4],pc))
  if ins.mnemonic in ('bl','blx'):
   dest=int(ins.op_str.lstrip('#'),16)
   if dest==0x16d96:return
   assert dest in (0x2a42a,0x2e8bc),(hex(pc),hex(dest))
   row['substitutions'].append(hex(dest));uc.reg_write(UC_ARM_REG_R0,1);uc.reg_write(UC_ARM_REG_PC,(pc+ins.size)|1)
 u.hook_add(UC_HOOK_CODE,hook)
 try:u.emu_start(target|1,0,count=500)
 except Exception as exc:row['error']=str(exc);row['pc']=hex(u.reg_read(UC_ARM_REG_PC))
 rows.append(row)
result={'sha256':digest,'scope':__doc__,'requests':rows,'other_dispatch_targets':[hex(t) for t in targets if t not in requests]}
a.out.write_text(json.dumps(result,indent=2))
assert all('stored_header' in r and r['service']==r['stored_service']==0x101 and r['method']==r['stored_method'] for r in rows)
assert len(rows)==61 and sorted(r['method'] for r in rows)==list(range(1,62))
print('Native header stores verified:',len(rows),'service 0101; methods:',sorted(r['method'] for r in rows))
