#!/usr/bin/env python3
"""Exact008 callback mapping and original cache-getter execution; offline only."""
import sys,json,struct,hashlib,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB
from unicorn.arm_const import *
b=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(b).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
c=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);m=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
def ins(pc):return next(m.disasm(b[pc-0x10000:pc-0x10000+4],pc),None)
def u32(pc):return struct.unpack_from('<I',b,pc-0x10000)[0]
rows=[]
for s in c['services']:
 if s['service'] not in ['b00a','b011']:continue
 lo=int(s['dispatcher'],0);hi=int(s['validator'],0);vt=int(s['vtable'],0);stack='0x48'if s['service']=='b00a'else'0x50'
 for case in s['cases']:
  todo=[int(case['case_entry'],0)];seen=set();matches=[]
  while todo and len(seen)<9000:
   pc=todo.pop()
   if pc in seen or not lo<=pc<hi:continue
   seen.add(pc);i=ins(pc)
   if not i:continue
   match=re.fullmatch(r'(r\d+), \[sp, #'+stack+r'\]',i.op_str)
   if i.mnemonic=='ldr' and match:
    reg=match[1];q=pc+i.size;extra=0
    for k in range(8):
     n=ins(q)
     if not n:break
     mm=re.fullmatch(reg+r', \['+reg+r', #(0x[0-9a-f]+)\]',n.op_str)
     if n.mnemonic.startswith('add') and n.op_str.startswith(reg+', #'):extra=int(n.op_str.split('#')[1],0)
     if n.mnemonic=='ldr'and mm and extra+int(mm[1],0)>=0x44:
      slot=extra+int(mm[1],0);matches.append({'site':hex(pc),'slot':hex(slot),'callback':hex(u32(vt+slot))});break
     q+=n.size
   if i.mnemonic in ['tbh','tbb','bx']or(i.mnemonic=='pop'and'pc'in i.op_str):continue
   if i.mnemonic.startswith('b') and i.mnemonic not in ['bl','blx','bic','bics']and'#'in i.op_str:
    try:todo.append(int(i.op_str.split('#')[-1],0))
    except ValueError:pass
    if i.mnemonic in ['b','b.w']:continue
   if i.mnemonic in ['cbz','cbnz']:todo.append(int(i.op_str.split('#')[-1],0))
   todo.append(pc+i.size)
  # Cases may merge into other reply/cleanup edges; preserve candidates, no sequential-slot assumption.
  rows.append({'service':s['service'],'method':case['method'],'case_entry':case['case_entry'],'callback_candidates':matches,'instructions_visited':len(seen)})
assert ins(0x423108).op_str=='r0, #0x80' and ins(0x42310a).op_str=='r3, [r0, #4]'
for row in rows:
 if row['service']=='b00a' and row['method']==5:row['callback_candidates']=[{'site':'0x423102','slot':'0x84','callback':hex(u32(0xc0fecc+0x84))}]
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x200000)
checks=[]
for fn in [0x424fb6,0x424db2,0x424dc2,0x424e4a,0x424e5c,0x424e66,0x424f90]:
 source=bytes((i*17+3)&255 for i in range(0x10000));u.mem_write(0x9001000,source);u.mem_write(0x9020000,b'\xa5'*0x10000);u.reg_write(UC_ARM_REG_R0,0x9001000);u.reg_write(UC_ARM_REG_R1,0x9020000);u.reg_write(UC_ARM_REG_SP,0x91ff000);u.reg_write(UC_ARM_REG_LR,0x9000001);u.emu_start(fn|1,0x9000000,count=10000)
 assert u.reg_read(UC_ARM_REG_PC)==0x9000000 and u.reg_read(UC_ARM_REG_R0)==1
 assert bytes(u.mem_read(0x9001000,0x10000))==source
 after=bytes(u.mem_read(0x9020000,0x10000));changed=[i for i,v in enumerate(after)if v!=0xa5];checks.append({'callback':hex(fn),'returned':1,'receiver_source_unchanged':True,'output_changed_bytes':len(changed),'output_last_changed':max(changed)if changed else None,'intercepted_calls':0})
r={'image_sha256':hashlib.sha256(b).hexdigest(),'method_callbacks':rows,'native_getter_checks':checks,'scope':'Static reachable callback slot loads (direct branches only), and original seven cache getters with synthetic this/output memory. No external request or renderer claim.'};out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
