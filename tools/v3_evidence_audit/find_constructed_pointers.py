#!/usr/bin/env python3
"""Bounded MOVW/MOVT pair candidates; no reachability inference."""
import argparse,json,hashlib,struct
from pathlib import Path
from capstone import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
targets={0x30d8c0:'scene_factory_wrapper',0x2ede70:'node_resource_builder',0x32ed3c:'composite_create',0x32f4ac:'composite_apply'};rows=[]
for mode,step in [(CS_MODE_ARM,4),(CS_MODE_THUMB,2)]:
 md=Cs(CS_ARCH_ARM,mode)
 for off in range(0,min(len(b)-36,0x430000),step):
  w=struct.unpack_from('<I',b,off)[0];h=w&65535
  if mode==CS_MODE_ARM:
   if w&0x0ff00000!=0x03000000:continue
  elif h&0xfbf0!=0xf240:continue
  ins=list(md.disasm(b[off:off+4],off+0x10000,count=1))
  if not ins or ins[0].mnemonic!='movw':continue
  reg,val=ins[0].op_str.split(', #');low=int(val,0)
  wanted=[(t,n) for t,n in targets.items() if t&65535==low or (t|1)&65535==low]
  if not wanted:continue
  ctx=list(md.disasm(b[off:off+36],off+0x10000))
  for i in ctx[1:]:
   if i.mnemonic=='movt' and i.op_str.startswith(reg+', #'):
    hi=int(i.op_str.split('#')[1],0);value=(hi<<16)|low
    for t,n in wanted:
     if value&~1==t:rows.append({'target':hex(t),'name':n,'site':hex(off+0x10000),'mode':'arm' if mode==CS_MODE_ARM else 'thumb','context':[f'{j.address:x} {j.mnemonic} {j.op_str}' for j in ctx]})
r={'sha256':sha,'scope':'Candidate MOVW/MOVT pairs within36bytes in executable prefix; intervening register writes and code membership require manual validation. No register/data/firmware writes.','rows':rows};a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(rows,indent=2))
