#!/usr/bin/env python3
"""Execute the actual action containing literal1EE to disambiguate its namespace.

Read-only source firmware/snapshot. A native subset runs in separate Unicorn RAM.
Only animation start, scheduler, logging and publication delivery are boundaries.
This is not external admission, rendering or timing proof.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from unicorn.arm_const import *

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve();sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from verify_hud_asset_package_008 import Native,SHA
 code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
 ram=(root/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin').read_bytes()
 class Lab(Native):
  def __init__(self):
   self.events=[];self.native_entries=[];self.bounds=[];super().__init__(code)
   for at,n in [(0xf60000,0x2900000-0xf60000),(0x2a00000,0x600000),(0x5000000,0x1000000),(0x9000000,0x10000)]:self.u.mem_map(at,n)
   self.u.mem_write(0xc60000,ram)
  def hook(self,u,pc,size,data):
   if pc in (0x2a722e,0x1a7232,0x2a5b04,0x2a5bb6,0x19767c,0x2a5e7a,0x2a5c72,0x2a8ad6,0x1426f0,0x142676,0x14270c,0x142720):
    self.native_entries.append({'pc':hex(pc),'r0':hex(u.reg_read(UC_ARM_REG_R0)),'r1':hex(u.reg_read(UC_ARM_REG_R1)),'r3':hex(u.reg_read(UC_ARM_REG_R3))})
   if pc in (0x191178,0x19117c,0x1911fe):
    self.events.append({'pc':hex(pc),'signal':hex(u.reg_read(UC_ARM_REG_R1))})
   if pc in (0x191178,0x19117c,0x1911fe,0x1b1626,0x1b18fc,0x1aaf48,0x2de392,0x3a8580,0x3a8698):
    row={'pc':hex(pc),'args':[hex(u.reg_read(r)) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]}
    if pc in (0x1b1626,0x1b18fc):
     ptr=u.reg_read(UC_ARM_REG_R0);row['resource_name']=bytes(u.mem_read(ptr,128)).split(b'\0')[0].decode(errors='replace') if ptr else None
    self.bounds.append(row);self.intercepts[hex(pc)]+=1;u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
   return super().hook(u,pc,size,data)
 n=Lab();before=bytes(n.u.mem_read(0x2392455,1)).hex();n.u.reg_write(UC_ARM_REG_SP,0x900f000);n.u.reg_write(UC_ARM_REG_LR,0x900fff0);error=None
 try:
  n.u.emu_start(0x2a722f,0x900fff0,count=1000000);assert n.u.reg_read(UC_ARM_REG_PC)==0x900fff0
 except Exception as e:error=str(e)+' pc='+hex(n.u.reg_read(UC_ARM_REG_PC))
 r={'firmware_sha256':SHA,'snapshot_sha256':hashlib.sha256(ram).hexdigest(),'action_id':'0x2bb','action_entry':'0x2a722e','native_entries':n.native_entries,'boundaries':n.bounds,'publications':n.events,'destination_before':before,'destination_after':bytes(n.u.mem_read(0x2392455,1)).hex(),'error':error,'limits':__doc__}
 d=Lab();d.u.mem_write(0x9008000,b'\x01\x01');d.u.reg_write(UC_ARM_REG_R0,0x1ee);d.u.reg_write(UC_ARM_REG_R1,0x9008000);d.u.reg_write(UC_ARM_REG_R2,2);d.u.reg_write(UC_ARM_REG_SP,0x900f000);d.u.reg_write(UC_ARM_REG_LR,0x900fff0)
 d.u.emu_start(0x1426f1,0x900fff0,count=10000);assert d.u.reg_read(UC_ARM_REG_PC)==0x900fff0
 descriptor=0x490998+24*0x1ee
 r['descriptor_probe']={'communication_enabled':d.u.mem_read(0xc7faa0,1)[0],'descriptor_address':hex(descriptor),'descriptor_words':[hex(d.word(descriptor+i*4)) for i in range(6)],'native_entries':d.native_entries,'publication_events':d.events,'boundary_substitutions':d.bounds,'destination_after':bytes(d.u.mem_read(0x2392455,1)).hex(),'classification':'Communication descriptor1EE has serializer1526d4 and NULL receive handler. Native dispatcher returns after reading NULL handler, not via fallback fanout. This is an internal deserialized-message fixture, not an external transport experiment.'}
 assert any(x['pc']=='0x14270c' and x['r3']=='0x0' for x in d.native_entries)
 assert not d.events and not d.bounds and d.u.mem_read(0x2392455,1)==b'\0'
 a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));assert error is None
if __name__=='__main__':main()
