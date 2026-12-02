"""Bounded stock HU adapter selection; not remote admission or receiver execution."""
from pathlib import Path
import struct,json,hashlib,argparse
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--image',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();p=args.image;data=p.read_bytes()
assert hashlib.sha256(data).hexdigest()=='cf4b7685a563b69b0626ab75493e3adf3782b29be75d161e7def801ed4d7c1b6'
def cpu():
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x700000);u.mem_map(0x800000,0x200000)
 with p.open('rb') as f:
  for s in ELFFile(f).iter_segments():
   if s['p_type']=='PT_LOAD':u.mem_write(s['p_vaddr'],s.data())
 u.reg_write(UC_ARM_REG_SP,0x80f000);u.reg_write(UC_ARM_REG_LR,0x800000)
 return u
cases=[]
for selector in range(8):
 u=cpu();u.mem_write(0x90007c,struct.pack('<III',0x910000,0x920000,0x930000));u.reg_write(UC_ARM_REG_R0,0x900000);u.reg_write(UC_ARM_REG_R1,selector);trace=[];assertion=[]
 def hook(uc,a,n,_):
  trace.append(hex(a))
  if a==0x1836b8:assertion.append(hex(a));uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x2700ac,0x800000,count=100)
 expected={1:0x910000,2:0x920000,4:0x930000}.get(selector)
 if expected is not None:assert not assertion and u.reg_read(UC_ARM_REG_R0)==expected
 else:assert assertion
 cases.append({'selector':selector,'selected_slot':{1:'0x7c',2:'0x80',4:'0x84'}.get(selector),'assertion_boundary':bool(assertion),'trace':trace})
u=cpu();u.reg_write(UC_ARM_REG_R5,0x900000);constructors=[];allocations=[]
def init_hook(uc,a,n,_):
 if a==0x270a20:uc.emu_stop();return
 if a==0x2f8e84:
  addr=0x910000+len(allocations)*0x1000;allocations.append({'size':uc.reg_read(UC_ARM_REG_R0),'address':hex(addr)});uc.reg_write(UC_ARM_REG_R0,addr);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 elif a in (0x2770b4,0x27c10c,0x27ecac):
  constructors.append({'address':hex(a),'object':hex(uc.reg_read(UC_ARM_REG_R0)),'access':hex(uc.reg_read(UC_ARM_REG_R1)),'third_argument':hex(uc.reg_read(UC_ARM_REG_R2))});uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_CODE,init_hook);u.emu_start(0x2709a8,0x270a20,count=100)
slots=struct.unpack('<III',u.mem_read(0x90007c,12));assert slots==(0x910000,0x911000,0x912000)
r={'image_sha256':hashlib.sha256(data).hexdigest(),'selector_cases':cases,'initialization_segment':{'start':'0x2709a8','stop':'0x270a20','allocations':allocations,'constructor_boundaries':constructors,'stored_slots':[hex(x) for x in slots]},'mapping':{'1':'PIA adapter','2':'Map adapter','4':'VRS adapter'},'scope':'Native getDxsAdapter executes for valid selectors with no intercepted calls. Invalid selectors stop at assertion boundary, not forced through. Initialization segment executes original allocation ordering and stores; allocation and adapter constructor bodies are explicitly substituted. No network or actual plugin lifecycle is exercised. These are HU DataExchange adapters, not Candera receiver package services.'}
args.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='selector_cases'},indent=2))
