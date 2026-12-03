#!/usr/bin/env python3
"""Read-only exact008 branch and stored-callback edge audit.

Raw encodings are independently decoded, but executable reachability is not
inferred from an address match. Contexts are evidence for manual classification.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_ARM
SHA='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
BASE=0x10000

def edges(data,targets,base=BASE):
 md=Cs(CS_ARCH_ARM,CS_MODE_THUMB); md.detail=True
 ma=Cs(CS_ARCH_ARM,CS_MODE_ARM); ma.detail=True
 results=[]
 for o in range(0,len(data)-4,2):
  h1,h2=struct.unpack_from('<HH',data,o)
  # All Thumb immediate wide branches. Require second-halfword bit15,
  # not a MOVW/T/other F000 instruction which formerly yielded false edges.
  if (h1&0xf800)==0xf000 and (h2&0x8000):
   for i in md.disasm(data[o:o+4],base+o,count=1):
    if i.size==4 and (i.mnemonic.startswith('b') and i.mnemonic not in ('bic','bic.w','bfi')):
     if i.operands and i.operands[0].type==2 and (i.operands[0].imm&~1) in targets:
      results.append(dict(site=hex(i.address),mode='Thumb',instruction=i.mnemonic+' '+i.op_str,target=hex(i.operands[0].imm&~1)))
  # narrow Thumb B and conditional B can reach nearby entry veneers.
  if (h1&0xf800)==0xe000 or (h1&0xf000)==0xd000:
   for i in md.disasm(data[o:o+2],base+o,count=1):
    if i.mnemonic.startswith('b') and i.operands and i.operands[0].type==2 and (i.operands[0].imm&~1) in targets:
     results.append(dict(site=hex(i.address),mode='Thumb',instruction=i.mnemonic+' '+i.op_str,target=hex(i.operands[0].imm&~1)))
  if o%4==0:
   w=struct.unpack_from('<I',data,o)[0]
   if (w&0x0e000000)==0x0a000000:
    for i in ma.disasm(data[o:o+4],base+o,count=1):
     if i.mnemonic.startswith('b') and i.operands and i.operands[0].type==2 and (i.operands[0].imm&~1) in targets:
      results.append(dict(site=hex(i.address),mode='ARM',instruction=i.mnemonic+' '+i.op_str,target=hex(i.operands[0].imm&~1)))
 return results

def literals(data,targets,base=BASE):
 out=[]
 for target in sorted(targets):
  for value in [target,target|1]:
   needle=struct.pack('<I',value); pos=0
   while (pos:=data.find(needle,pos))>=0:
    out.append(dict(at=hex(base+pos),value=hex(value),aligned=(base+pos)%4==0));pos+=1
 return out

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--image',type=Path,required=True);p.add_argument('--targets',nargs='+',type=lambda s:int(s,16),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
 r=dict(image_sha256=SHA,targets=[hex(x) for x in a.targets],edges=edges(b,set(a.targets)),stored_addresses=literals(b,set(a.targets)),limits='Matching instruction encodings and literal words, not universal executable reachability. Overlapping Thumb halfwords, data and ARM/Thumb ambiguity require classification. No code or runtime state changed.')
 a.output.write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({'edges':len(r['edges']),'stored_addresses':r['stored_addresses']},indent=2))
if __name__=='__main__':main()
