"""Captured QNX ARM images in a bounded offline CPU fixture, never a booted HU.
Real ELF relocations and native CHB code; host allocation/log/OS boundaries are
explicit. Unresolved function imports fail if executed rather than return success.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from collections import Counter, deque
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_HOOK_MEM_READ
from unicorn.arm_const import *

ROOT=Path(__file__).resolve().parents[4]
CTL_SHA='71b2813f6ae243f3a01d8b134cc6aaddf47aa32b6b712d1202085d68e246f04a'
MOST_SHA='63f534151854b50e9a8fd4cdd19f4d8837828d6c9a15ee9097dc97d609f3bc8f'
STOP=0x30000000

class Native:
 def __init__(self,root=ROOT,primary='controller',extra_images=(),image_specs=None):
  self.u=Uc(UC_ARCH_ARM,UC_MODE_ARM);self.images=[];self.exports={};self.traps={};self.names={};self.calls=Counter();self.last=deque(maxlen=30);self.nexttrap=0x31000000;self.heap=0x40100000;self.boundaries=[];self.entries=[];self.custom={}
  self.u.mem_map(STOP,0x100000);self.u.mem_map(0x31000000,0x100000);self.u.mem_map(0x40000000,0x1000000)
  bundle=root/'outputs/car-session-consolidated-2026-11-16/bundle/files'
  specs=[('NavNBTEvoController',0,CTL_SHA),('libimp_sys_most_base_nbt.cpp-ne.so.17',0x10000000,MOST_SHA),('libsys_colibry.cpp-ne.so.7',0x11000000,'d66bd39fab5fe8a7a72014025d95134ee84880ade1da93b3a5d5c55f9430f035'),('libcpp-ne.so.4',0x12000000,'5c8aea895d865499899e6f45242e8ac03fa95757f9cc2c22862969fef2b578b3'),('libSysMoCCAFrameworkSharedSo.cpp-ne.so.11',0x13000000,'140ee2e9816b91b58f6b0d81df6a609e533035892710c54c4e520147a548ff15'),('libc.so.3',0x14000000,'7d1199d75bd1187dc3e1842fa89320e9eb82d7215ccf4ce251edcf033cf46baf')]
  if image_specs is not None:specs=[]
  for path,bias,sha in image_specs or ():self.load(path,bias,sha)
  for name,bias,sha in specs:
   if name=='NavNBTEvoController' and primary=='most':
    self.load(root/'outputs/headunit-capture/offline-analysis/most',0,'b114af0fed2a02a89245c133b79f68e0df0120084b5b67ab1fb4abba444af511');continue
   paths=list(bundle.glob('*-'+name));assert len(paths)==1,(name,paths)
   self.load(paths[0],bias,sha)
  for path,bias,sha in extra_images:self.load(path,bias,sha)
  self.relocate()
  self.u.hook_add(UC_HOOK_CODE,self.hook)
  self.u.hook_add(UC_HOOK_MEM_INVALID,self.invalid)
  for copy in self.unresolved_copies:
   if copy["size"]:self.u.hook_add(UC_HOOK_MEM_READ,self.missing_copy,copy,begin=copy["address"],end=copy["address"]+copy["size"]-1)
 def missing_copy(self,u,access,address,size,value,copy):
  raise RuntimeError(("read unresolved COPY relocation",copy))
 def load(self,path,bias,expected):
  data=path.read_bytes();sha=hashlib.sha256(data).hexdigest()
  if expected:assert sha==expected,(path,sha)
  with path.open('rb') as f:
   e=ELFFile(f);segs=[s for s in e.iter_segments() if s['p_type']=='PT_LOAD']
   lo=min(s['p_vaddr'] for s in segs)&~4095;hi=(max(s['p_vaddr']+s['p_memsz'] for s in segs)+4095)&~4095
   self.u.mem_map(bias+lo,hi-lo)
   for s in segs:self.u.mem_write(bias+s['p_vaddr'],s.data())
   dyn=next(s for s in e.iter_segments() if s['p_type']=='PT_DYNAMIC')
   symbol_table=e.get_section_by_name('.dynsym') or dyn
   syms=[dict(name=s.name,value=s['st_value'],size=s['st_size'],section=s['st_shndx'],type=s['st_info']['type']) for s in symbol_table.iter_symbols()]
   for s in syms:
    if s['section'] not in ('SHN_UNDEF',):
     addr=bias+s['value'] if s['section']!='SHN_ABS' else s['value']
     self.exports.setdefault(s['name'],addr);self.names[addr]=s['name']
   tables=[section for section in e.iter_sections() if isinstance(section,RelocationSection)] or list(dyn.get_relocation_tables().values())
   rels=[dict(offset=r['r_offset'],type=r['r_info_type'],sym=r['r_info_sym']) for section in tables for r in section.iter_relocations()]
  self.images.append(dict(path=str(path),sha256=sha,bias=bias,syms=syms,rels=rels))
 def resolve(self,name):
  if name in self.exports:return self.exports[name]
  for a,n in self.traps.items():
   if n==name:return a
  a=self.nexttrap;self.nexttrap+=16;self.traps[a]=name;self.names[a]=name;return a
 def relocate(self):
  self.relocations=Counter();self.unresolved_copies=[];copies=[]
  for im in self.images:
   for r in im['rels']:
    p=im['bias']+r['offset'];a=self.w(p);typ=r['type'];s=im['syms'][r['sym']];self.relocations[str(typ)]+=1
    if typ==23:v=im['bias']+a
    elif typ in (2,3,21,22):
     v=self.resolve(s['name'])
     if typ in (2,3):v+=a
     if typ==3:v-=p
    elif typ==20:
     providers=[dict(addr=image['bias']+z['value']) for image in self.images if image!=im for z in image['syms'] if z['name']==s['name'] and z['section']!='SHN_UNDEF']
     if not providers:
      self.unresolved_copies.append(dict(name=s['name'],address=p,size=s['size']));continue
     copies.append((p,providers[0]['addr'],s['size']));continue
    elif typ==0:continue
    else:raise RuntimeError(('unsupported relocation',typ))
    self.word(p,v&0xffffffff)
  # COPY data must be taken after provider pointer relocations.
  for destination,source,size in copies:self.u.mem_write(destination,bytes(self.u.mem_read(source,size)))
 def w(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def word(self,a,v):self.u.mem_write(a,struct.pack('<I',v))
 def alloc(self,n):
  a=self.heap;self.heap+=(max(n,16)+15)&~15;assert self.heap<0x40f00000;return a
 def string(self,a,maxlen=4096):return bytes(self.u.mem_read(a,maxlen)).split(b'\0')[0]
 def ret(self,v=0):self.u.reg_write(UC_ARM_REG_R0,v);self.u.reg_write(UC_ARM_REG_PC,self.u.reg_read(UC_ARM_REG_LR))
 def invalid(self,u,access,address,size,value,user):raise RuntimeError(('memory',access,hex(address),size,'pc',hex(u.reg_read(UC_ARM_REG_PC)),'recent',[hex(x) for x in self.last]))
 def hook(self,u,pc,size,user):
  self.last.append(pc)
  if pc in self.custom:self.custom[pc](self);return
  name=self.names.get(pc)
  if not name:return
  self.calls[name]+=1
  args=[u.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
  if name in ('malloc','_Znwj','_Znaj'):
   self.boundaries.append(dict(name=name,args=args));self.ret(self.alloc(args[0]));return
  if name in ('free','_ZdlPv','_ZdaPv'):
   self.ret();return
  if 'CHBTraceScope' in name and ('sendFormatted' in name or 'sendError' in name):self.ret();return
  if name in self.traps.values():raise RuntimeError(('unresolved import',name,[hex(x) for x in args], 'lr',hex(u.reg_read(UC_ARM_REG_LR))))
 def call(self,a,args=(),stack=()):
  sp=STOP+0xff000;self.u.reg_write(UC_ARM_REG_SP,sp)
  for reg,value in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):self.u.reg_write(reg,value)
  for i,v in enumerate(stack):self.word(sp+4*i,v)
  self.u.reg_write(UC_ARM_REG_LR,STOP)
  try:self.u.emu_start(a,STOP,count=2000000)
  except Exception as exc:raise RuntimeError({"error":str(exc),"pc":hex(self.u.reg_read(UC_ARM_REG_PC)),"last":[hex(p) for p in self.last],"recent_named_calls":list(self.calls.items())[-10:]}) from exc
  assert self.u.reg_read(UC_ARM_REG_PC)==STOP,hex(self.u.reg_read(UC_ARM_REG_PC))
  return self.u.reg_read(UC_ARM_REG_R0)
 def symbol(self,n):return self.exports[n]

if __name__=='__main__':
 n=Native();print(json.dumps(dict(images=[{k:v for k,v in x.items() if k not in ('syms','rels')} for x in n.images],relocations=n.relocations,unresolved=len(n.traps)),indent=2))
