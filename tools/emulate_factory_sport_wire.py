#!/usr/bin/env python3
"""Execute original sport-property decoders with an in-memory stream fixture."""
import argparse, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('hmi',type=Path);p.add_argument('hmibase',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sha=hashlib.sha256(a.hmi.read_bytes()).hexdigest()
assert sha=='fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'
# Constructor at247a4f4 uses literal2479e0c and GOT+5cd0 for object2b18.
with a.hmi.open('rb') as f:
 e=ELFFile(f)
 matches=[]
 for sec in e.iter_sections():
  if sec['sh_type'] in ('SHT_REL','SHT_RELA'):
   for relocation in sec.iter_relocations():
    if relocation['r_offset']==0x39e7930+0x5cd0:
     symbol=e.get_section(sec['sh_link']).get_symbol(relocation['r_info_sym'])
     matches.append((symbol.name,symbol['st_value']))
 assert matches==[('_ZTVN11CPxyVehicle25CNewCurrentUnitsStatusExtE',0x39dadc8)]
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
def load(path,ranges,base=0):
 with path.open('rb') as f:
  e=ELFFile(f)
  for address,size in ranges:
   for seg in e.iter_segments():
    if seg['p_vaddr']<=address and address+size<=seg['p_vaddr']+seg['p_filesz']:
     f.seek(seg['p_offset']+address-seg['p_vaddr']);u.mem_map(base+address,size);u.mem_write(base+address,f.read(size));break
   else:raise ValueError(hex(address))
load(a.hmi,[(0x2462000,0x2000),(0x2482000,0x2000),(0x2191000,0x2000),(0x2195000,0x2000),(0x2182000,0x1000),(0x25b000,0x1000),(0x210000,0x1000)])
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
# The EngineSpeed2 decoder accepts the full wire scalar range. This is not
# proof that all raw values represent meaningful RPM; our7700RPM ceiling is
# a separate application validity policy and is deliberately unchanged.
rpm_cases=0
for raw in (0,1,30800,30801,65535):
 result,data=run(0x24625d4,struct.pack('>H',raw))
 assert result==1 and struct.unpack('<H',data[:2])[0]==raw and state['valid'] and state['notifications']==2
 rpm_cases+=1
for n in (0,1):
 result,data=run(0x24625d4,b'\x60\xe0'[:n]);assert result==0 and not state['valid'] and state['notifications']==0;rpm_cases+=1
checks+=rpm_cases
for raw in range(256):
 for payload in (bytes([raw,31]),bytes([47,raw])):
  result,data=run(0x2463518,payload)
  assert result==1 and data[:2]==payload and state['valid'] and state['notifications']==2
  checks+=1
for n in range(2):
 result,data=run(0x2463518,b'\x32\x40'[:n]);assert result==0 and not state['valid'] and state['notifications']==0;checks+=1
payload=bytes.fromhex('0c0d12340123abcd')
result,data=run(0x24839a0,payload)
assert result==1 and struct.unpack('<IIIIHH',data)==(12,13,0x12,0x34,0x123,0xabcd) and state['valid'];checks+=1
for n in range(8):
 result,data=run(0x24839a0,payload[:n]);assert result==0 and not state['valid'] and state['notifications']==0;checks+=1
for i in (0,1):
 for raw in (16,255):
  bad=bytearray(payload);bad[i]=raw;result,data=run(0x24839a0,bytes(bad));assert result==0 and not state['valid'] and state['error']==17;checks+=1
# C1F constructor GOT relocation identifies CNewCurrentUnitsStatusExt.
# Execute all byte values at each of its twelve wire positions.
unit_maxima=[255,31,3,3,7,7,3,7,3,15,15,15]
unit_cases=0
for field,maximum in enumerate(unit_maxima):
 for raw in range(256):
  payload=bytearray(12);payload[field]=raw
  result,_=run(0x24828e0,bytes(payload))
  accepted=raw<=maximum
  assert bool(result)==accepted and state['valid']==accepted
  assert state['notifications']==(2 if accepted else 0)
  if accepted:assert struct.unpack('<12I',bytes(u.mem_read(OBJ+0x78,48)))==tuple(payload)
  unit_cases+=1
for length in range(12):
 result,_=run(0x24828e0,bytes(length))
 assert result==0 and not state['valid'] and state['notifications']==0
 unit_cases+=1
checks+=unit_cases
report=dict(hmi_sha256=sha,hmibase_sha256=hashlib.sha256(a.hmibase.read_bytes()).hexdigest(),native_cases_passed=checks,engine_speed2_cases=rpm_cases,engine_speed2_wire_range=[0,65535],c1f_cases=unit_cases,c1f_field_maxima=unit_maxima,c1f_power_unit_byte=9,c1f_torque_unit_byte=10,c7b=['torque_percent_u8','power_percent_u8'],c7a=['scale_code_a_u8_0_to_15','scale_code_b_u8_0_to_15','metadata_a_u8','metadata_b_u8','metadata_c_u16_big_endian','metadata_d_u16_big_endian'],fixtures=['in-memory IHmiStream read callback','validity setter and observer notifications','error recording'],limits='Native property parsing and native UInt16 conversion executed; outer DSI transport, physical units, metadata semantics and live availability are not established.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
