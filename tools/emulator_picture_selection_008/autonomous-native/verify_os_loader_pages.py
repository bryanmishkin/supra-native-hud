"""Exact008 OS loader_pages client contract; isolated native execution only.
Named-object lookup, IPC send, fallback release and status handling are fixture
boundaries. Does not demonstrate a registered server, binary loader, authorized
service admission, or executable-image delivery.
"""
import argparse,json,hashlib,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import *
SHA='39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
cache=struct.unpack_from('<I',b,0xa7238)[0]
class Fixture:
 def __init__(self,lookup_status=0,send_status=0):
  self.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);self.u.mem_map(0x40800000,0x200000);self.u.mem_write(0x40800000,b);self.u.mem_map(0x41040000,0x10000);self.u.mem_map(0x50000000,0x20000);self.calls=[];self.lookup_status=lookup_status;self.send_status=send_status;self.u.hook_add(UC_HOOK_CODE,self.hook)
 def word(self,p):return struct.unpack('<I',self.u.mem_read(p,4))[0]
 def hook(self,u,pc,size,data):
  if pc==0x408af1bc:
   dst,name,flags=[u.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)];text=bytes(u.mem_read(name,64)).split(b'\0')[0].decode();self.calls.append(dict(kind='lookup_boundary',name=text,flags=hex(flags)))
   if not self.lookup_status:u.mem_write(dst,struct.pack('<I',0x12345678))
   u.reg_write(UC_ARM_REG_R0,self.lookup_status)
  elif pc==0x408a87d0:
   handle,request,reply=[u.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)];words=list(struct.unpack('<4I',u.mem_read(request,16)));self.calls.append(dict(kind='ipc_boundary',handle=hex(handle),request_words=words,reply=reply));u.reg_write(UC_ARM_REG_R0,self.send_status)
  elif pc==0x408a7d88:self.calls.append(dict(kind='fallback_boundary',argument=hex(u.reg_read(UC_ARM_REG_R0))));u.reg_write(UC_ARM_REG_R0,0)
  elif pc==0x408b667a:self.calls.append(dict(kind='status_boundary',status=u.reg_read(UC_ARM_REG_R0)))
  else:return
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 def call(self,entry,arg):
  self.u.reg_write(UC_ARM_REG_SP,0x50010000);self.u.reg_write(UC_ARM_REG_LR,0x50000001);self.u.reg_write(UC_ARM_REG_R0,arg);self.u.emu_start(entry,0x50000000,count=10000);assert self.u.reg_read(UC_ARM_REG_PC)==0x50000000;return self.u.reg_read(UC_ARM_REG_R0)
rows=[]
for label,lookup,send,entry in [('lookup_then_cached',0,0,0x408a71f9),('lookup_failed_cached_absent',7,0,0x408a71f9),('send_failed',0,9,0x408a71f9),('caller_fallback',7,0,0x4088667f)]:
 f=Fixture(lookup,send);returns=[f.call(entry,0x11223344),f.call(entry,0x55667788)]
 assert len([x for x in f.calls if x['kind']=='lookup_boundary'])==1
 for x in f.calls:
  if x['kind']=='lookup_boundary':assert x['name']=='loader_pages'
  if x['kind']=='ipc_boundary':assert x['request_words'][0]==0x82 and x['request_words'][2:]==[0,0] and x['reply']==0
 if lookup:assert not any(x['kind']=='ipc_boundary' for x in f.calls)
 rows.append(dict(case=label,returns=returns,cache=hex(f.word(cache)),calls=f.calls))
report=dict(scope=__doc__,sha256=SHA,client='0x408a71f8',caller='0x4088667e',cache=hex(cache),cases=rows,interpretation='Client sends opcode0x82 plus one scalar/object token to named service; no image buffer,length,ELF parsing or entrypoint execution occurs. Caller uses it in cleanup loops with direct object-release fallback; server implementation/admission unproven.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':[r['case'] for r in rows],'cache':hex(cache)}))
