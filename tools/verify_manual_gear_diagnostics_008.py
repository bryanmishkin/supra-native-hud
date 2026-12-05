#!/usr/bin/env python3
"""Pinned, offline receiver read-handler execution; never connects to a car.

Static RAM initialization is native. OS critical sections and SetEvent are inert;
the pending application callback is explicitly staged, not scheduler proof.
Development assertions remain errors. MMIO is disclosed zero-filled laboratory
state. This is not a complete ECU diagnostic service/session implementation.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
 UC_ARM_REG_R3, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP)
FP_SHA='1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'
S=0x3000000;END=S+0xfff0
class Native:
 def __init__(self, image, ram):
  self.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
  for a,n in [(0,0x40000),(0x1000000,0x180000),(0x1a00000,0x100000),(S,0x10000),(0xb0600000,0x100000)]:self.u.mem_map(a,n)
  self.u.mem_write(0x1000000,image);self.u.mem_write(0,ram);self.trace=[];self.gear_reads=[];self.low_reads=set();self.last=[];self.responses=[];self.os=[]
  self.u.hook_add(UC_HOOK_CODE,self.hook);self.u.hook_add(UC_HOOK_MEM_READ,self.readhook)
 def write(self,a,v):self.u.mem_write(a,v)
 def read(self,a,n):return bytes(self.u.mem_read(a,n))
 def word(self,a,v):self.write(a,struct.pack('<I',v))
 def readhook(self,u,typ,a,n,v,d):
  if any(a<e and a+n>s for s,e in [(0x3fad,0x3fae),(0x3ef9,0x3efa),(0x5a30,0x5a3c),(0x4c80,0x4c8c),(0x1a02b4c,0x1a02b70)]):self.gear_reads.append([hex(u.reg_read(UC_ARM_REG_PC)),hex(a),n])
  if a<0x40000:self.low_reads.add(a)
 def hook(self,u,a,n,d):
  self.last=(self.last+[a])[-20:]
  if a==END:u.emu_stop();return
  if a in (0x104596c,0x10459d0,0x1045a20,0x1045a7c,0x10471b0):
   self.os.append(hex(a));u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  if a==0x10060aa:raise RuntimeError('native development assertion '+str([u.reg_read(r) for r in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]]))
  if a==0x102ca9e:self.responses.append(self.read(u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)).hex())
 def call(self,a,*args):
  u=self.u
  for r,v in zip([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3],args):u.reg_write(r,v)
  u.reg_write(UC_ARM_REG_SP,S+0xf000);u.reg_write(UC_ARM_REG_LR,END|1);u.emu_start(a|1,END,count=100000)
  if u.reg_read(UC_ARM_REG_PC)!=END:raise RuntimeError('instruction limit '+hex(u.reg_read(UC_ARM_REG_PC)))
  return u.reg_read(UC_ARM_REG_R0)
 def query(self,did):
  src,raw,resp,desc=S+0x1000,S+0x2000,S+0x3000,S+0x4000
  self.write(raw,struct.pack('>H',did));self.write(src,struct.pack('<IH',raw,2));self.word(src+8,resp);self.write(src+0x14,struct.pack('<H',0x400))
  assert self.call(0x10f9510,src,desc)==1
  self.word(desc+8,0);gate=self.call(0x10f4fe0,desc)
  if gate:return dict(validation=gate,nrc=self.read(desc+0xc,1).hex())
  self.word(desc+8,1);pending=self.call(0x10f4fe0,desc)
  if pending!=10:return dict(validation=gate,dispatch=pending,nrc=self.read(desc+0xc,1).hex())
  self.call(0x10ed0de)
  result=self.call(0x10f4fe0,desc);n=struct.unpack('<H',self.read(desc+0x18,2))[0]
  return dict(validation=gate,dispatch=pending,completion=result,nrc=self.read(desc+0xc,1).hex(),reply_body=self.read(resp,n+2).hex(),internal=self.responses)


def initialize(image):
 assert hashlib.sha256(image).hexdigest()==FP_SHA
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
 for a,n in [(0,0x40000),(0x1000000,0x180000),(0x1a00000,0x100000),(S,0x10000),(0xb0600000,0x100000)]:u.mem_map(a,n)
 u.mem_write(0x1000000,image);u.reg_write(UC_ARM_REG_SP,S+0xf000);u.reg_write(UC_ARM_REG_R0,0x1000184)
 u.emu_start(0x100045d,0x1000942,count=10000000)
 assert u.reg_read(UC_ARM_REG_PC)==0x1000942
 return bytes(u.mem_read(0,0x40000))


def verify(image):
 ram=initialize(image);n=Native(image,ram)
 assert n.call(0x10fd85c)==104
 registry=[dict(zip(('sid','did','class','conditions','flags'),struct.unpack('<HHIII',ram[0x1d894+16*i:0x1d894+16*(i+1)]))) for i in range(104)]
 controls=[]
 for did in (0x4020,0xd031,0x5940,0x5881,0x4150):
  n=Native(image,ram)
  r=dict(did=hex(did))
  try:r.update(n.query(did))
  except Exception as e:r.update(error=str(e),last=[hex(x) for x in n.last])
  r['gear_reads']=n.gear_reads;controls.append(r)
 assert controls[0]['reply_body']=='402001f4' and controls[0]['completion']==0
 assert not controls[0]['gear_reads']
 # Change the gear cache through the real setter; the nearby4020 leaf remains
 # a constant read. Synthetic values here are disclosed fixture inputs.
 constants=[]
 for value in range(1,7):
  n=Native(image,ram);n.call(0x1026772,value);assert n.read(0x3fad,1)==bytes([value])
  n.gear_reads.clear();r=n.query(0x4020)
  assert r['reply_body']=='402001f4' and not n.gear_reads
  constants.append(dict(synthetic_cache=value,response=r))
 return dict(fp_sha256=FP_SHA,initialized_ram_sha256=hashlib.sha256(ram).hexdigest(),
  registry=registry,read_controls=controls,constant_controls=constants,
  limits='Only selected initialized read branches executed; callback staged; OS notifications inert; no network or physical target. Remaining seven audit branches retain their assertion/MMIO failures. No receiver-wide diagnostic absence claim.')


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--fp',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 report=verify(a.fp.read_bytes())
 with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(dict(registered_rows=len(report['registry']),read_controls=report['read_controls'],constant_controls=len(report['constant_controls']))))
if __name__=='__main__':main()
