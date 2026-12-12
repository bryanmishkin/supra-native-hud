#!/usr/bin/env python3
"""Execute the pinned native capture task's error/latch decisions offline.

The capture port, logger, sleep and KSS publication are explicit fixtures. The
port failure value 59 comes from the separately observed initialized emulator.
This test proves task retry semantics, not the cause of the port failure.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_PC,UC_ARM_REG_LR,UC_ARM_REG_SP
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
assert not a.output.exists()
# Native error-description table, not host errno or an inferred error name.
error,pointer=struct.unpack_from('<II',b,0xaefb70-0x10000)
name=b[pointer-0x10000:].split(b'\0',1)[0].decode()
assert (error,name)==(59,'WaitingForSend')
rows=[]
remembered=struct.unpack_from('<I',b,0x10efe8-0x10000)[0]
for label,requests,returns,expected in [
 ('failed-start-stays-requested',[1]*8,[59],[1,0]),
 ('off-on-retries',[1,1,1,0,0,1,1,1],[59,0],[2,1]),
 ('successful-start-does-not-repeat',[1]*8,[0],[1,0])]:
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b)
 u.mem_map(0xd00000,0x100000);u.mem_map(0x3000000,0x10000)
 def w(addr,value):u.mem_write(addr,struct.pack('<I',value))
 # Retained native initialized wrapper fields; not a receiver-memory operation.
 w(0xd38b10,2);u.mem_write(0xd38b14,b'\1');w(0xd38b18,0x3001000)
 u.mem_write(0xd38b1c,bytes([requests[0],1]));u.mem_write(remembered,b'\0')
 calls=[];cycles=[]
 def hook(cpu,pc,size,data):
  if pc==0x18c738:
   result=returns[min(sum(x['kind']=='start' for x in calls),len(returns)-1)]
   calls.append(dict(kind='start',cycle=len(cycles),result=result));cpu.reg_write(UC_ARM_REG_R0,result)
  elif pc==0x18c76a:calls.append(dict(kind='stop',cycle=len(cycles),result=0));cpu.reg_write(UC_ARM_REG_R0,0)
  elif pc==0x39dc30:
   if cpu.reg_read(UC_ARM_REG_LR)&~1==0x10efa4:
    cycles.append(dict(request=requests[len(cycles)],remembered=cpu.mem_read(remembered,1)[0]))
    if len(cycles)==len(requests):cpu.emu_stop();return
    cpu.mem_write(0xd38b1c,bytes([requests[len(cycles)]]))
  elif pc not in (0x159dee,0x13ced4):return
  cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 u.hook_add(UC_HOOK_CODE,hook);u.reg_write(UC_ARM_REG_SP,0x300f000);u.reg_write(UC_ARM_REG_LR,0x300e001)
 u.emu_start(0x10ef65,0x300e000,count=20000)
 assert len(cycles)==len(requests)
 assert [sum(x['kind']==kind for x in calls) for kind in ('start','stop')]==expected,(label,calls)
 assert all(x['request']==x['remembered'] for x in cycles)
 rows.append(dict(case=label,calls=calls,cycles=cycles))
a.output.write_text(json.dumps(dict(passed=True,source_sha256=sha,error_code=error,error_name=name,cases=rows,scope=__doc__),indent=2)+'\n')
print('PASS: native failed start is latched; repeated On does not retry; Off/On permits a new attempt.')
