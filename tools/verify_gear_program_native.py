#!/usr/bin/env python3
"""Execute the retained CANDevicesHybrid D09 decoder offline; not a live gear mapping."""
import argparse, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('hmi',type=Path);p.add_argument('hmibase',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert not a.output.exists(), 'refusing to overwrite evidence'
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
load(a.hmi,[(0x224c000,0x2000),(0x2191000,0x2000),(0x2195000,0x2000),(0x2182000,0x1000),(0x25b000,0x1000),(0x210000,0x1000)])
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
 return u.reg_read(UC_ARM_REG_R0),bytes(u.mem_read(OBJ+0x78,30))
checks=0
for program in range(256):
 for gear in ([0,1,6,9,15,16,255] if program<=7 else [1]):
  payload=bytes([program,gear,0x12,0x34,0x56,0x78])+bytes.fromhex('1234abcdffff')
  result,data=run(0x224cc7c,payload)
  valid=program<=7 and gear<=15
  assert bool(result)==valid and state['valid']==valid
  if valid:
   assert struct.unpack('<6I3H',data)==(program,gear,0x12,0x34,0x56,0x78,0x1234,0xabcd,0xffff)
   assert state['position']==12 and state['notifications']==2
  checks+=1
for length in range(12):
 result,_=run(0x224cc7c,(bytes([1,6,0,0,0,0])+bytes(6))[:length])
 assert not result and not state['valid'];checks+=1
# Registration, named class and native Status method are separate from semantic mapping.
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
with a.hmi.open('rb') as f:
 e=ELFFile(f)
 def read(address,size):
  for seg in e.iter_segments():
   if seg['p_vaddr']<=address and address+size<=seg['p_vaddr']+seg['p_filesz']:
    f.seek(seg['p_offset']+address-seg['p_vaddr']);return f.read(size)
  raise ValueError(hex(address))
 sym=next(s for s in e.get_section_by_name('.dynsym').iter_symbols() if s.name=='_ZTVN20CPxyCANDevicesHybrid22CGearboxProgramDisplayE')
 assert sym['st_value']==0x39b6960 and struct.unpack('<I',read(0x39b6960+32,4))[0]==0x224cc7c
 registration=[(i.mnemonic,i.op_str) for i in Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(read(0x2249d94,20),0x2249d94)]
 assert registration[-2:]==[('movw','r2, #0xd09'),('bl','#0x21918f4')],registration
report=dict(hmi_sha256=sha,hmibase_sha256=hashlib.sha256(a.hmibase.read_bytes()).hexdigest(),cases=checks,
 service='CANDevicesHybrid C0, instance from registry',function='0xD09',decoder='0x224cc7c',
 object_offset='0x165c',registration=registration,payload_bytes_consumed=12,
 layout=['enum8 0..7','enum8 0..15','uint8','uint8','uint8','uint8','uint16 BE','uint16 BE','uint16 BE'],
 limits='Original native Status decoder with modeled stream/validity/notification boundaries. This verifies format, not live availability, meaning of each field, connection to 0x0F3/0x3FD or manual-gear mapping. Do not promote second byte to displayed gear.')
a.output.parent.mkdir(parents=True,exist_ok=True)
with a.output.open('x') as f:json.dump(report,f,indent=2)
print(json.dumps(report))
