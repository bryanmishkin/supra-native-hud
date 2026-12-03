#!/usr/bin/env python3
"""Resolve the actual initialized animation-provider slots and bounded lookups.

Uses copied initialized RAM with unchanged firmware. Executes named lookups, not
scene animation, external admission or destination injection. Logs native/OS
boundaries explicitly. The original snapshot and source firmware are read-only.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM,CS_MODE_THUMB
from unicorn.arm_const import *

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve();sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from verify_hud_asset_package_008 import Native,SHA
 code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes();assert hashlib.sha256(code).hexdigest()==SHA;b=bytes(65536)+code
 ram=(root/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin').read_bytes()
 class Lab(Native):
  def __init__(self):
   self.trace=[];self.pubs=[];super().__init__(code)
   for at,n in [(0xf60000,0x2900000-0xf60000),(0x2a00000,0x600000),(0x5000000,0x1000000),(0x9000000,0x10000)]:self.u.mem_map(at,n)
   self.u.mem_write(0xc60000,ram)
  def hook(self,u,pc,size,data):
   if pc in (0x2e9e70,0x2f99a8,0x2e5b10,0x2ed020,0x2f9ccc):
    self.trace.append({'pc':hex(pc),'args':[hex(u.reg_read(r)) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]})
   if pc in (0x191178,0x19117c,0x1911fe):self.pubs.append({'pc':hex(pc),'signal':hex(u.reg_read(UC_ARM_REG_R1))})
   return super().hook(u,pc,size,data)
  def call(self,pc,*args):
   for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):self.u.reg_write(r,v)
   self.u.reg_write(UC_ARM_REG_SP,0x900f000);self.u.reg_write(UC_ARM_REG_LR,0x900fff0)
   self.u.emu_start(pc,0x900fff0,count=2000000)
   assert self.u.reg_read(UC_ARM_REG_PC)==0x900fff0,hex(self.u.reg_read(UC_ARM_REG_PC))
  def string(self,p):return bytes(self.u.mem_read(p,256)).split(b'\0')[0].decode(errors='replace')
  def typename(self,vtable):return self.string(self.word(self.word(vtable+4)+4))
 n=Lab();app=0x2393f90;provider=n.word(app+0x40);vtable=n.word(provider+0x1c);target=n.word(vtable+0x44);cache=provider+0x34;cachevt=n.word(cache)
 assert provider==0x29ce6c8 and vtable==0xabf634 and target==0x2e9e70
 assert n.typename(vtable)=='Candera::DefaultAssetProvider'
 cases=[]
 for ident in [0x63,0x5a,0x59,0x60,0x5f,0x93,0x94,0x97,0x98]:
  name=n.word(0x514a90+ident*12);n.words(0x9008000,0);start=len(n.trace);n.call(target,provider,0x9008000,name);obj=n.word(0x9008000)
  assert obj
  cases.append({'animation_id':hex(ident),'name':n.string(name),'name_pointer':hex(name),'object':hex(obj),'object_secondary_vtable':hex(n.word(obj+4)),'object_type':n.typename(n.word(obj+4)),'trace':n.trace[start:]})
 assert not n.pubs and n.u.mem_read(0x2392455,1)==b'\0'
 disassembly={}
 for lo,hi,mode in [(0x1b167a,0x1b168a,CS_MODE_THUMB),(0x1b193c,0x1b194c,CS_MODE_THUMB),(0x1b19e8,0x1b19f8,CS_MODE_THUMB),(0x2e9e70,0x2e9e78,CS_MODE_ARM),(0x2f99a8,0x2f9dd8,CS_MODE_ARM)]:
  md=Cs(CS_ARCH_ARM,mode);disassembly[f'{lo:x}-{hi:x}']=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[lo:hi],lo)]
 out={'firmware_sha256':SHA,'snapshot_sha256':hashlib.sha256(ram).hexdigest(),'app_root':hex(app),'provider':hex(provider),'provider_vtable':hex(vtable),'provider_type':n.typename(vtable),'resolved_sites':{hex(pc):{'slot':'0x44','target':hex(target)} for pc in [0x1b1688,0x1b194a,0x1b19f6]},'cache':{'address':hex(cache),'vtable':hex(cachevt),'type':n.typename(cachevt),'asset_kind':n.word(cache+0x1c),'package_manager':hex(n.word(cache+0x20)),'failure_removal_slot_0c':hex(n.word(cachevt+0xc))},'native_cases':cases,'publications':n.pubs,'intercepts':dict(n.intercepts),'destination_after':'00','disassembly':disassembly,'classification':'The actual owner resolves to the existing named animation cache. Cache misses use native package lookup2E5B10; no new externally registered operation or destination producer was found. The fixed callers select names from the firmware animation catalog, not uploaded callback addresses. Nine bounded native named lookups return real Candera animation objects without any HMI publication. This is an existing provider dependency, not evidence of external replacement admission.','limits':__doc__};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('disassembly',)},indent=2))
if __name__=='__main__':main()
