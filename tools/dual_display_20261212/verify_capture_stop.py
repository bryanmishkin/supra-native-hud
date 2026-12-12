#!/usr/bin/env python3
"""Native capture-stop ownership decisions and asynchronous receive guard.

Original instructions execute in Unicorn. OS/peripheral operations are explicit
fixtures. Kernel cases execute only the identified state-check basic block, not
a complete kernel call. Neither fixture establishes the historical race trigger.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import *
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--image',type=Path,required=True);p.add_argument('--kernel',type=Path,required=True)
p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();k=a.kernel.read_bytes()
assert hashlib.sha256(b).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
assert hashlib.sha256(k).hexdigest()=='39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
assert not a.output.exists()
rows=[]
for state,reset,drain in ((0,0,0),(2,0,0),(1,0,0),(1,74,0),(1,59,138)):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b)
 u.mem_map(0x3000000,0x10000)
 def w(addr,v):u.mem_write(addr,struct.pack('<I',v))
 pool=0x3001000;device=0x3002000;descriptor=0x3003000
 w(pool,device);w(device+0x13c,descriptor);w(descriptor+0x60,0x294)
 w(pool+0xa4,0x292);w(pool+0xb0,state)
 calls=[]
 boundaries={0x3a2364:('activity-reset',reset),0x3a3fe4:('event-drain',drain),
  0x1b3f8:('disable-dma',0),0x10d1f8:('disable-csi',0),0x18d16:('mask-interrupt',0)}
 def hook(cpu,pc,size,data):
  if pc in boundaries:
   name,value=boundaries[pc];calls.append(dict(kind=name,result=value))
   cpu.reg_write(UC_ARM_REG_R0,value);cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
 u.hook_add(UC_HOOK_CODE,hook);u.reg_write(UC_ARM_REG_R0,pool);u.reg_write(UC_ARM_REG_R1,0)
 u.reg_write(UC_ARM_REG_SP,0x300f000);u.reg_write(UC_ARM_REG_LR,0x300e001)
 u.emu_start(0x10c131,0x300e000,count=1000)
 final=struct.unpack('<I',u.mem_read(pool+0xb0,4))[0]
 assert len(calls)==(5 if state==1 else 0)
 assert final==(0 if state==1 else state)
 rows.append(dict(initial_state=state,modeled_reset=reset,modeled_drain=drain,calls=calls,final_state=final))
guards=[]
for state in (58,59,76):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x40800000,(len(k)+4095)&~4095);u.mem_write(0x40800000,k)
 u.mem_map(0x3000000,4096);u.mem_write(0x300001c,bytes([state]));u.reg_write(UC_ARM_REG_R5,0x3000000)
 observed=[]
 def guard(cpu,pc,size,data):
  if pc in (0x408be08a,0x408bdd2e):observed.append(dict(pc=hex(pc),result=cpu.reg_read(UC_ARM_REG_R0)));cpu.emu_stop()
 u.hook_add(UC_HOOK_CODE,guard);u.emu_start(0x408bdd23,0x408be08c,count=50)
 assert len(observed)==1
 assert observed[0]['pc']==('0x408be08a' if state in (58,59) else '0x408bdd2e')
 if state in (58,59):assert observed[0]['result']==state
 guards.append(dict(activity_state=state,observed=observed[0]))
a.output.write_text(json.dumps(dict(passed=True,scope=__doc__,source_sha256=hashlib.sha256(b).hexdigest(),
 kernel_sha256=hashlib.sha256(k).hexdigest(),stop_cases=rows,kernel_guard_cases=guards),indent=2)+'\n')
print('PASS: native stop skips stopped port, ignores modeled reset/drain errors; waiting activity rejects a new receive.')
