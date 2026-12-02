#!/usr/bin/env python3
"""Verify native case-to-vtable callback references; private symbol-free labels."""
import argparse,json,struct,hashlib,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--coverage',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();m=Cs(CS_ARCH_ARM,CS_MODE_THUMB);rows=[]
def ins(pc):return next(m.disasm(b[pc-0x10000:pc-0x10000+4],pc),None)
def string(val):return b[val-0x10000:val-0x10000+160].split(b'\0')[0].decode(errors='replace')
for case in json.loads(a.coverage.read_text())['services'][0]['cases']:
 method=case['method'];slot=0x44+(method-1)*8;ptr=struct.unpack_from('<I',b,0xc0c778-0x10000+slot)[0];fn=ptr&~1;queue=[int(case['case_entry'],0)];seen=set();found=[];unresolved=[]
 while queue and len(seen)<6000:
  pc=queue.pop()
  if pc in seen or not 0x409d1a<=pc<0x41427a:continue
  seen.add(pc);i=ins(pc)
  if not i:unresolved.append(hex(pc));continue
  if i.mnemonic.startswith('ldr') and re.match(r'r[0-9]+, \[r[0-9]+, #',i.op_str):
   off=int(i.op_str.split('#')[1].split(']')[0],0)
   if off==slot:found.append(hex(pc))
  if i.mnemonic.startswith('add') and '#' in i.op_str:
   match=re.fullmatch(r'(r[0-9]+), (?:r[0-9]+, )?#(0x[0-9a-f]+|[0-9]+)',i.op_str)
   if match:
    reg,off=match.group(1),int(match.group(2),0);n=ins(pc+i.size)
    if n and n.mnemonic.startswith('ldr') and re.fullmatch(r'r[0-9]+, \['+reg+r', #'+hex(slot-off)+r'\]',n.op_str):found.append(hex(pc))
    if n and n.mnemonic.startswith('ldr') and n.op_str.endswith('['+reg+', #4]') and off+4==slot:found.append(hex(pc))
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
 for pc in seen:
  i=ins(pc)
  if i.mnemonic.startswith('ldr') and i.op_str.endswith(', [sp, #0x124]'):
   reg=i.op_str.split(',')[0];q=pc+i.size;v=ins(q)
   if v.op_str!=reg+', ['+reg+']':continue
   q+=v.size;v=ins(q);off=0
   if v.mnemonic.startswith('add') and '#' in v.op_str:off=int(v.op_str.split('#')[-1],0);q+=v.size;v=ins(q)
   if v.mnemonic.startswith('ldr') and '['+reg+', #' in v.op_str:
    off+=int(v.op_str.split('#')[-1].split(']')[0],0)
    if 0x44<=off<=0x224 and off%8==4:candidates.append({'site':hex(pc),'slot':hex(off),'callback':hex(struct.unpack_from('<I',b,0xc0c778-0x10000+off)[0])})
 rows.append(dict(actual_callback_candidates=candidates,method=method,case=case['case_entry'],slot=hex(slot),callback=hex(ptr),name=labels[0],reachable_slot_loads=found,visited_instruction_count=len(seen),unresolved_indirect_tables=unresolved))
names={r['callback']:r['name'] for r in rows}
for r in rows:
 assert len(r['actual_callback_candidates'])==1,(r['method'],r['actual_callback_candidates'])
 actual=r.pop('actual_callback_candidates')[0];r['callback']=actual['callback'];r['slot']=actual['slot'];r['name']=names[actual['callback']];r['callback_load_site']=actual['site'];r.pop('reachable_slot_loads')
a.out.write_text(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'scope':'Original case control flow, direct branches followed, callees not traversed. Reachable slot loads confirm each case references expected callback; does not prove every runtime path or effects. Original callback references its domain label.','methods':rows},indent=2));print('verified',len(rows))
