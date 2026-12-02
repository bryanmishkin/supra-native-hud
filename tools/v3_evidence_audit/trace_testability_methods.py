#!/usr/bin/env python3
"""Verify native case-to-vtable callback references; private symbol-free labels."""
import argparse,json,struct,hashlib,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--coverage',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e';m=Cs(CS_ARCH_ARM,CS_MODE_THUMB);rows=[]
def ins(pc):return next(m.disasm(b[pc-0x10000:pc-0x10000+4],pc),None)
def string(val):return b[val-0x10000:val-0x10000+160].split(b'\0')[0].decode(errors='replace')
for case in json.loads(a.coverage.read_text())['services'][0]['cases']:
 method=case['method'];slot=0x44+(method-1)*8;ptr=struct.unpack_from('<I',b,0xc0c778-0x10000+slot)[0];fn=ptr&~1;queue=[int(case['case_entry'],0)];seen=set();unresolved=[]
 while queue and len(seen)<6000:
  pc=queue.pop()
  if pc in seen or not 0x409d1a<=pc<0x41427a:continue
  seen.add(pc);i=ins(pc)
  if not i:unresolved.append(hex(pc));continue
  if i.mnemonic in ['tbh','tbb']:unresolved.append(hex(pc));continue
  if i.mnemonic=='bx' or (i.mnemonic=='pop' and 'pc' in i.op_str):continue
  if i.mnemonic.startswith('b') and i.mnemonic not in ['bl','blx','bic','bics'] and '#' in i.op_str:
   try:target=int(i.op_str.split('#')[-1],0);queue.append(target)
   except ValueError:pass
   if i.mnemonic in ['b','b.w']:continue
  if i.mnemonic in ['cbz','cbnz']:queue.append(int(i.op_str.split('#')[-1],0))
  queue.append(pc+i.size)
 labels=[]
 for i in m.disasm(b[fn-0x10000:fn-0x10000+180],fn):
  val=None
  if i.mnemonic=='adr':val=((i.address+4)&~3)+int(i.op_str.split('#')[1],0)
  if i.mnemonic=='ldr' and '[pc,' in i.op_str:val=struct.unpack_from('<I',b,((i.address+4)&~3)+int(i.op_str.split('#')[1].split(']')[0],0)-0x10000)[0]
  if val and 0x10000<=val<len(b)+0x10000 and 'invoked server side' in string(val):labels.append(string(val).split("'")[1])
  if (i.mnemonic=='bx' and i.op_str=='lr') or (i.mnemonic=='pop' and 'pc' in i.op_str):break
 assert labels,(method,labels)
 candidates=[]
 for pc in sorted(seen):
  i=ins(pc)
  if not (i.mnemonic.startswith('ldr') and i.op_str.endswith(', [sp, #0x124]')):continue
  reg=i.op_str.split(',')[0];q=pc+i.size;tracked={reg:('object',0)}
  # Follow callback setup, including direct branches across literal pools. Arguments can be
  # prepared between the vtable load and the indirect call.
  for _ in range(40):
   v=ins(q)
   if not v:break
   args=v.op_str.split(', ');dst=args[0];kind=v.mnemonic.split('.')[0]
   if kind=='blx':
    target=tracked.get(dst)
    if target and target[0]=='callback':
     off=target[1]
     assert 0x44<=off<=0x224 and off%8==4
     candidates.append({'site':hex(pc),'call_site':hex(q),'slot':hex(off),'callback':hex(struct.unpack_from('<I',b,0xc0c778-0x10000+off)[0])})
    break
   if kind=='b':
    q=int(v.op_str.lstrip('#'),0);continue
   if kind in ('bl','bx') or kind.startswith('cb'):break
   load=re.fullmatch(r'(\w+), \[(\w+), #(0x[0-9a-f]+|[0-9]+)\]',v.op_str)
   deref=re.fullmatch(r'(\w+), \[(\w+)\]',v.op_str)
   if kind=='ldr' and deref:
    d,base=deref.groups();val=tracked.get(base);tracked.pop(d,None)
    if val and val[0]=='object':tracked[d]=('vtable',0)
   elif kind=='ldr' and load:
    d,base,offset=load.groups();val=tracked.get(base)
    tracked.pop(d,None)
    if val and val[0]=='vtable':tracked[d]=('callback',val[1]+int(offset,0))
   elif kind in ('add','adds') and '#' in v.op_str:
    base=args[1] if len(args)==3 else dst;val=tracked.get(base)
    tracked.pop(dst,None)
    if val and val[0]=='vtable':tracked[dst]=('vtable',val[1]+int(args[-1][1:],0))
   elif kind in ('mov','movs'):
    val=tracked.get(args[1]);tracked.pop(dst,None)
    if val:tracked[dst]=val
   elif kind not in ('cmp','tst','str','strb','strh','nop'):
    tracked.pop(dst,None)
   q+=v.size
 rows.append(dict(actual_callback_candidates=candidates,method=method,case=case['case_entry'],slot=hex(slot),callback=hex(ptr),name=labels[0],visited_instruction_count=len(seen),unresolved_indirect_tables=unresolved))
names={r['callback']:r['name'] for r in rows}
for r in rows:
 assert len(r['actual_callback_candidates'])==1,(r['method'],r['actual_callback_candidates'])
 actual=r.pop('actual_callback_candidates')[0];r['callback']=actual['callback'];r['slot']=actual['slot'];r['name']=names[actual['callback']];r['callback_load_site']=actual['site'];r['callback_call_site']=actual['call_site']
# Independently execute every resolved setup using original instructions and
# vtable bytes. Stop at BLX, before entering callbacks or causing effects.
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_SP,UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12,UC_ARM_REG_PC
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x100000)
registers=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12]
for r in rows:
 for reg in registers:u.reg_write(reg,0x9004000)
 u.reg_write(UC_ARM_REG_SP,0x9080000)
 u.mem_write(0x9080124,struct.pack('<I',0x9001000));u.mem_write(0x9001000,struct.pack('<I',0xc0c778))
 start=int(r['callback_load_site'],0);stop=int(r['callback_call_site'],0)
 u.emu_start(start|1,stop,count=80);assert u.reg_read(UC_ARM_REG_PC)==stop
 targetreg=ins(stop).op_str;regnum=12 if targetreg=='ip' else int(targetreg[1:])
 value=u.reg_read(registers[regnum]);assert value==int(r['callback'],0),(r['method'],hex(value),r['callback'])
 r['native_setup_verified']=True
a.out.write_text(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'scope':'All 61 case-to-callback mappings resolved from reachable instructions and verified by native execution of each callback setup, stopped before BLX. Original callback diagnostic strings identify names. Does not execute callback bodies or establish external transport, scene effects or arbitrary artwork admission.','methods':rows},indent=2));print('verified',len(rows))
