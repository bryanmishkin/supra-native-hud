"""Bounded constant-reference candidates for the OS ResourceManager callback.
Not complete alias/dataflow analysis or proof no dynamic setter exists.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM,CS_MODE_THUMB
p=argparse.ArgumentParser();p.add_argument('--segments',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();hits=[];images=[];literals=[]
for f in a.segments.glob('*.bin'):
 if 'flash' in f.name:continue
 b=f.read_bytes();base=int(f.stem.split('-')[1],16);base=0x10000 if base==0x49800000 else base;images.append({'name':f.name,'sha256':hashlib.sha256(b).hexdigest()})
 for target in (0x40b03e00,0x40b03e04):
  v=struct.pack('<I',target);start=0
  while (pos:=b.find(v,start))>=0:literals.append({'image':f.name,'address':hex(base+pos),'target':hex(target)});start=pos+1
 for mode,step in [(CS_MODE_THUMB,2),(CS_MODE_ARM,4)]:
  m=Cs(CS_ARCH_ARM,mode);m.detail=True
  for off in range(0,len(b)-4,step):
   if mode==CS_MODE_THUMB and int.from_bytes(b[off:off+2],'little')&0xfbf0!=0xf240:continue
   if mode==CS_MODE_ARM and int.from_bytes(b[off:off+4],'little')&0x0ff00000!=0x03000000:continue
   i=next(m.disasm(b[off:off+4],base+off,count=1),None)
   if not i or i.mnemonic!='movw' or not 0x3d00<=i.operands[1].imm<=0x3e04:continue
   ctx=list(m.disasm(b[off:off+44],base+off));reg=i.operands[0].reg
   if any(j.mnemonic=='movt' and j.operands[0].reg==reg and j.operands[1].imm==0x40b0 for j in ctx):hits.append({'image':f.name,'mode':'thumb' if step==2 else 'arm','site':hex(i.address),'context':[f'{j.address:x} {j.mnemonic} {j.op_str}' for j in ctx]})
r={'images':images,'movw_movt_candidates':hits,'literal_pointer_candidates':literals,'scope':'All decoded nonflash segments: literal callback/base pointer bytes and nearby ARM/Thumb MOVW/MOVT constructions of 40b03d00..40b03e04 within44bytes. Candidates may include data. Not exhaustive alias, indirect, computed-base, linker relocation or interprocess reference analysis.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'images':len(images),'constant_candidates':len(hits),'literal_candidates':len(literals)}))
