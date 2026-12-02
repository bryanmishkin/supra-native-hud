#!/usr/bin/env python3
"""Execute the pinned native Vehicle GearBox decoder; no receiver changes."""
import argparse, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('hmi',type=Path);p.add_argument('hmibase',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sha=hashlib.sha256(a.hmi.read_bytes()).hexdigest()
assert sha=='fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
def load(path,ranges,base=0):
 with path.open('rb') as f:
  e=ELFFile(f)
  for address,size in ranges:
   for seg in e.iter_segments():
    if seg['p_vaddr']<=address and address+size<=seg['p_vaddr']+seg['p_filesz']:
     f.seek(seg['p_offset']+address-seg['p_vaddr']);u.mem_map(base+address,size);u.mem_write(base+address,f.read(size));break
   else:raise ValueError(hex(address))
load(a.hmi,[(0x2465000,0x2000),(0x2482000,0x2000),(0x2191000,0x2000),(0x2195000,0x2000),(0x2182000,0x1000),(0x25b000,0x1000),(0x210000,0x1000)])
load(a.hmibase,[(0x3a000,0x1000)],0x50000000)
# Pin the native scalar implementation as well as its exported symbol.
assert hashlib.sha256(a.hmibase.read_bytes()).hexdigest()=='14d7681c9aa012d91c6ae5192c1dbbdb0b2c1f293f38382383d9ebe485503bfa'
with a.hmibase.open('rb') as f:
 e=ELFFile(f);s=next(s for s in e.get_section_by_name('.dynsym').iter_symbols() if s.name=='_Z10readUInt16P10IHmiStreamRt')
 assert s['st_value']==0x3a77c and s['st_size']==92
OBJ,MSG,VT,READ,END,STACK=0x10000000,0x10001000,0x10002000,0x10003000,0x10004000,0x10010000
u.mem_map(OBJ,0x5000);u.mem_map(STACK,0x10000)
def w32(at,v):u.mem_write(at,struct.pack('<I',v))
w32(MSG+12,VT);w32(VT+8,READ)
state={}
def ret(value=None):
 if value is not None:u.reg_write(UC_ARM_REG_R0,value)
 u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
def hook(uc,addr,size,unused):
 if addr==END:uc.emu_stop()
 elif addr==READ:
  n=uc.reg_read(UC_ARM_REG_R2);pos=state['position'];data=state['payload']
  if pos+n>len(data):ret(0)
  else:
   uc.mem_write(uc.reg_read(UC_ARM_REG_R1),data[pos:pos+n]);state['position']+=n;ret(1)
 elif addr==0x210574:uc.reg_write(UC_ARM_REG_PC,0x5003a77c)
 elif addr==0x21929c8:state['valid']=bool(uc.reg_read(UC_ARM_REG_R1));ret()
 elif addr==0x21824ac:state['notifications']+=1;ret()
 elif addr==0x21954d0:state['error']=uc.reg_read(UC_ARM_REG_R1);ret(0)
u.hook_add(UC_HOOK_CODE,hook)
def run(entry,payload):
 state.clear();state.update(payload=payload,position=0,valid=True,notifications=0,error=None)
 u.mem_write(OBJ,b'\0'*256);u.mem_write(MSG+8,b'\x0c')
 u.reg_write(UC_ARM_REG_R0,OBJ);u.reg_write(UC_ARM_REG_R1,MSG);u.reg_write(UC_ARM_REG_SP,STACK+0xf000);u.reg_write(UC_ARM_REG_LR,END)
 u.emu_start(entry,END,count=2000);assert u.reg_read(UC_ARM_REG_PC)==END
 return u.reg_read(UC_ARM_REG_R0),bytes(u.mem_read(OBJ+0x78,20))
checks=0
for raw in range(256):
 result,data=run(0x2465f7c,bytes([raw]))
 assert bool(result)==(raw<=15) and state['valid']==(raw<=15)
 if raw<=15:assert struct.unpack('<I',data[:4])[0]==raw and state['notifications']==2
 checks+=1
result,_=run(0x2465f7c,b'');assert not result and not state['valid'];checks+=1
# Pin the factory GearBox class and the constructor's function-ID registration.
with a.hmi.open('rb') as f:
 e=ELFFile(f);symbol=next(s for s in e.get_section_by_name('.dynsym').iter_symbols() if s.name=='_ZTVN11CPxyVehicle8CGearBoxE')
 assert symbol['st_value']==0x39dbfc8
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
 def read(address,size):
  for seg in e.iter_segments():
   if seg['p_vaddr']<=address and address+size<=seg['p_vaddr']+seg['p_filesz']:
    f.seek(seg['p_offset']+address-seg['p_vaddr']);return f.read(size)
 assert struct.unpack('<I',read(0x39dbfc8+8*4,4))[0]==0x2465f7c
 registration=[(x.mnemonic,x.op_str) for x in Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(read(0x2477f9c,20),0x2477f9c)]
 assert registration==[('add','r0, r4, #0xac0'),('mov','r1, r4'),('add','r0, r0, #0xc'),('mov','r2, #0x228'),('bl','#0x21918f4')]
 # Constructor stores GearBox vtable at Vehicle+ACC via the actual ELF relocation.
 literal=struct.unpack('<I',read(0x2478f2c+8+0xdd8,4))[0]
 got=0x2478cf8+8+struct.unpack('<I',read(0x2478ce8+8+0xff4,4))[0]
 matches=[]
 for sec in e.iter_sections():
  if sec['sh_type'] in ('SHT_REL','SHT_RELA'):
   for rel in sec.iter_relocations():
    if rel['r_offset']==got+literal:matches.append(e.get_section(sec['sh_link']).get_symbol(rel['r_info_sym']).name)
 assert matches==['_ZTVN11CPxyVehicle8CGearBoxE'],matches
report=dict(hmi_sha256=sha,native_gear_cases_passed=checks,wire_bytes=1,native_enum_range=[0,15],function='Vehicle05/00:228',object_offset='0xacc',decoder='0x2465f7c',registration=registration,display_mapping_provenance='Native speed-lock distinguishes1=N,3=P; reference vehicle.hpp defines2=R,4=D,5+ numbered forward gear. Forward-number mapping is a candidate pending actual Supra capture.',limits='Isolated native decoding with fixture stream/notification helpers. No live gear availability or per-gear car validation claimed.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2));print(json.dumps(report))
