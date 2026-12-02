#!/usr/bin/env python3
"""Offline exact-008 list publication/dispatch and memory-stream contracts.
Synthetic internal delivery is NOT external admission or successful package decode.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import *
SHA='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
class Fixture:
 def __init__(self,b):
  self.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); self.u.mem_map(0x10000,(len(b)+4095)&~4095);self.u.mem_write(0x10000,b);self.u.mem_map(0xc60000,0x6000000-0xc60000);self.u.mem_map(0x9000000,0x10000)
  self.cache={};self.pubs=[];self.registrations=[];self.u.hook_add(UC_HOOK_CODE,self.hook)
 def word(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def put(self,a,*v):self.u.mem_write(a,struct.pack('<'+'I'*len(v),*v))
 def hook(self,u,a,s,d):
  r0=u.reg_read(UC_ARM_REG_R0);r1=u.reg_read(UC_ARM_REG_R1)
  if a==0x3918b8:u.reg_write(UC_ARM_REG_R0,0x9008000)
  elif a in (0x1b0972,0x2de392,0x195ab2):pass
  elif a in (0x19117c,0x191178):
   val=bytes(u.mem_read(r0,1 if r1 in (0x12c,0x153) else 4));self.cache[r1]=val;self.pubs.append({'event':hex(r1),'value':val.hex()})
  elif a==0x191184:u.mem_write(r0,self.cache[r1])
  elif a in (0x1b2784,0x1b27bc,0x1b27a0):self.registrations.append({'entry':hex(a),'source':hex(r0)})
  elif a==0x1ab072:
   def string(p):
    out=b''
    while bytes(u.mem_read(p,1))!=b'\0':out+=bytes(u.mem_read(p,1));p+=1
    return out
   u.reg_write(UC_ARM_REG_R0,int(string(r0)!=string(r1)))
  elif a==0x3a2c54:
   u.mem_write(r0,bytes(u.mem_read(r1,u.reg_read(UC_ARM_REG_R2))))
  else:return
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 def call(self,a,*args):
  for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):self.u.reg_write(r,v)
  self.u.reg_write(UC_ARM_REG_SP,0x900f000);self.u.reg_write(UC_ARM_REG_LR,0x900fff1);self.u.emu_start(a,0x900fff0,count=200000)
  assert self.u.reg_read(UC_ARM_REG_PC)==0x900fff0,hex(self.u.reg_read(UC_ARM_REG_PC))
  return self.u.reg_read(UC_ARM_REG_R0)
def verify(b):
 assert hashlib.sha256(b).hexdigest()==SHA
 f=Fixture(b);u=f.u
 vector,name,source,source2,wanted=0x9001000,0x9002000,0x9003000,0x9004000,0x9005000
 u.mem_write(name,b'custom.ce51\0');f.put(vector,source,name,1)
 # Native setter's publication-enabled flag is a modeled initialized prerequisite.
 u.mem_write(0x20529e5,b'\1')
 state=0x242aac8;f.put(state+0x14,wanted);f.put(wanted,name,0);u.mem_write(state+0x10,b'\1')
 f.call(0x193f25,vector,1);f.call(0x2b6fa5,0x12c,0)
 first=list(f.registrations);assert len(first)==1 and first[0]['source']==hex(source)
 # Change only input list and republish: native dispatcher has completed its plan.
 f.put(vector,source2,name,1);f.call(0x193f25,vector,1);f.call(0x2b6fa5,0x12c,0)
 assert f.registrations==first
 after_done=len(f.registrations)
 # A deliberate internal plan-index reset is a fixture intervention, not an API.
 u.mem_write(state+0x13,b'\0');f.call(0x2b6fa5,0x12c,0)
 assert len(f.registrations)==2 and f.registrations[-1]['source']==hex(source2)
 # Exact native memory stream constructor/open/read/seek, modeled memcpy only.
 obj,dst=0x9006000,0x9007000;u.mem_write(source,b'FIRST123');f.call(0x2fa718,obj,source);f.call(0x2fa764,obj)
 f.call(0x2fa774,obj,dst,1,8);assert bytes(u.mem_read(dst,8))==b'FIRST123'
 u.mem_write(source,b'NEXT!456');f.call(0x2fa7a8,obj,0,0);f.call(0x2fa774,obj,dst,1,8);assert bytes(u.mem_read(dst,8))==b'NEXT!456'
 return {'passed':True,'image_sha256':SHA,'publications':f.pubs,'registrations':f.registrations,'republication_after_plan_completed_added_registration':len(first)!=after_done,'internal_index_reset_required_in_fixture':True,'native_memory_stream_rereads_changed_bytes':True,'external_admission_proved':False,'scope':'Native setter/publisher, dispatch callback/plan and memory stream constructor/open/read/seek. Modeled TLS, metadata/logging, internal event delivery/cache, string comparison, memcpy and registration adapter boundary. Synthetic pointers and explicit initialized-state/plan setup; no package decode, GPU binding or external service exercised.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.image.read_bytes());a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
