#!/usr/bin/env python3
"""Exact008 service admission and method selection; no network or receiver writes.
All 16-bit IDs tested at native validator; dispatcher selection uses prepared
message/stack and stops before handler execution. No decoder or application proof.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()=="4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e";u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0x9000000,0x100000)
services={'0101':(0xc0c778,0x41427a,0x409ea4,0x409eb2,0x409eb8,61),'b00e':(0x5028b4,0x161e10,0x15fe7c,0x15fe90,0x15fe94,11),'b006':(0x502b80,0x16655a,0x163562,0x163576,0x16357c,16),'b009':(0x502638,0x15eeba,0x15ea9c,None,None,1),'b00a':(0xc0fecc,0x4233b6,0x421bee,0x421c06,0x421c0c,8),'b011':(0xc106cc,0x41fd2e,0x41fc86,None,None,7)}
expected={'0101':list(range(1,62)),'b00e':list(range(1,6))+list(range(7,12)),'b006':list(range(1,5))+list(range(7,25)),'b009':[1],'b00a':list(range(1,9))+[17],'b011':[1,2,6,7,8,14,15]}
rows=[]
for service,(vt,validator,start,tbh,table,count) in services.items():
 accepted=[]
 for method in range(65536):
  u.mem_write(0x9001002,struct.pack('<H',method));u.reg_write(UC_ARM_REG_R1,0x9001000);u.reg_write(UC_ARM_REG_LR,0x9000001);u.emu_start(validator|1,0x9000000,count=100)
  assert u.reg_read(UC_ARM_REG_PC)==0x9000000
  if u.reg_read(UC_ARM_REG_R0):accepted.append(method)
 assert accepted==expected[service]
 cases=[]
 if table:
  for method in range(1,count+1):
   half=struct.unpack_from('<H',b,table-0x10000+(method-1)*2)[0];target=tbh+4+half*2
   u.mem_write(0x9001002,struct.pack('<H',method));u.reg_write(UC_ARM_REG_R5,0x9001000);u.reg_write(UC_ARM_REG_R6,0x9001000);u.reg_write(UC_ARM_REG_SP,0x90f0000)
   u.emu_start(start|1,target,count=100);assert u.reg_read(UC_ARM_REG_PC)==target,(service,method,hex(target),hex(u.reg_read(UC_ARM_REG_PC)))
   cases.append({'method':method,'case_entry':hex(target),'validator_accepts':method in accepted})
 else:
  targets={'b009':{1:0x15eaa4},'b011':{1:0x41e654,2:0x41ed94,6:0x41f3cc,7:0x41f9f2,8:0x41f6ac,14:0x41ea5c,15:0x41f142}}[service]
  for method,target in targets.items():
   u.mem_write(0x9001002,struct.pack('<H',method));u.reg_write(UC_ARM_REG_R5,0x9001000);u.reg_write(UC_ARM_REG_SP,0x90f0000);u.emu_start(start|1,target,count=100);assert u.reg_read(UC_ARM_REG_PC)==target;cases.append({'method':method,'case_entry':hex(target),'validator_accepts':True})
 if service=='b00a':
  u.mem_write(0x9001002,struct.pack('<H',17));u.reg_write(UC_ARM_REG_R6,0x9001000);u.reg_write(UC_ARM_REG_SP,0x90f0000);u.emu_start(start|1,0x422eaa,count=100);assert u.reg_read(UC_ARM_REG_PC)==0x422eaa;cases.append({'method':17,'case_entry':'0x422eaa','validator_accepts':True})
 rows.append({'service':service,'vtable':hex(vt),'validator':hex(validator),'ids_tested':65536,'accepted_ids':accepted,'dispatcher':hex(struct.unpack_from('<I',b,vt-0x10000+0x1c)[0]&~1),'cases':cases,'scope':'Selection only, before body parser/handler; fixture message and stack; no external ingress or frame rendering.'})
a.out.write_text(json.dumps({'image_sha256':hashlib.sha256(b).hexdigest(),'services':rows},indent=2));print(json.dumps({r['service']:{'accepted':r['accepted_ids'],'case_count':len(r['cases'])} for r in rows}))
