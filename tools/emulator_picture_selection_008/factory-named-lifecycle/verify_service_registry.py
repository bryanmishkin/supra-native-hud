#!/usr/bin/env python3
"""Bounded exact-008 service vector admission; no sockets or vehicle."""
import json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_R0,UC_ARM_REG_R1
ROOT=Path(__file__).resolve().parents[5]
b=(ROOT/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b)
u.mem_map(0x9000000,0x100000)
w=lambda a,v:u.mem_write(a,struct.pack('<I',v))
r=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
manager=0x9010000; vector=0x9008000;stop=0x9000000
w(manager+0x20,vector);w(manager+0x24,0);w(manager+0x28,6)
def hook(uc,a,n,x):
 if a==0x2de392:uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 elif a==stop:uc.emu_stop()
u.hook_add(UC_HOOK_CODE,hook)
def add(index,service):
 obj=0x9040000+index*0x1000
 u.mem_write(obj+4,struct.pack('<HH',service,1))
 u.reg_write(UC_ARM_REG_SP,0x90ff000);u.reg_write(UC_ARM_REG_LR,stop|1);u.reg_write(UC_ARM_REG_R0,manager);u.reg_write(UC_ARM_REG_R1,obj)
 u.emu_start(0x17552d,0,count=10000)
 assert u.reg_read(UC_ARM_REG_PC)==stop
 return {'service':hex(service),'result':u.reg_read(UC_ARM_REG_R0),'count':r(manager+0x24)}
rows=[add(i,s) for i,s in enumerate([0xb00e,0xb006,0xb009,0xb00a,0xb005])]
rows.append(add(1,0xb006));assert rows[-1]['result']==0 and rows[-1]['count']==5
assert all(x['result']==1 for x in rows[:5])
out={'scope':'Native 0x17552c counted registry admission only. Manager vector and service objects host-initialized; logger 0x2de392 substituted. No service constructors, network startup, upload, named-resource binding, or vehicle execution.', 'rows':rows,'pass':True}
p=ROOT/'outputs/v3-factory-named-lifecycle-2026-12-02/native-service-registry.json';p.write_text(json.dumps(out,indent=2));print(json.dumps(out))
# Execute the actual initializer's bounded add segment for each platform branch.
from unicorn.arm_const import UC_ARM_REG_R6,UC_ARM_REG_R7
platform=0
segment_stop=0x15cb9e
for address,service in [(0xe75e24,0xb00e),(0xe8a7ac,0xb006),(0xe802e8,0xb009),(0xe94c70,0xb00a),(0xeb33d0,0xb011),(0xec9fe0,0xb005)]:
 try:u.mem_map(address&~4095,0x6000)
 except:pass
 u.mem_write(address+4,struct.pack('<HH',service,1))
def segment_hook(uc,a,n,x):
 if a==0x15c506:
  uc.reg_write(UC_ARM_REG_R0,platform);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 elif a==segment_stop:uc.emu_stop()
u.hook_add(UC_HOOK_CODE,segment_hook)
branches=[]
for platform in (2,1,16):
 w(manager+0x24,0)
 add(7,0x101) # Existing 0x405584 registration, before bounded segment.
 u.reg_write(UC_ARM_REG_SP,0x90ff000);u.reg_write(UC_ARM_REG_R6,manager);u.reg_write(UC_ARM_REG_R7,0xe8a7ac)
 u.emu_start(0x15cb25,0,count=10000)
 assert u.reg_read(UC_ARM_REG_PC)==segment_stop
 objects=[r(vector+i*4) for i in range(r(manager+0x24))]
 ids=[struct.unpack('<H',u.mem_read(a+4,2))[0] for a in objects]
 expected=[0x101,0xb00e,0xb006,0xb009,0xb00a]+([0xb011] if platform==2 else [0xb005] if platform<=15 else [])
 assert ids==expected
 branches.append({'platform':platform,'objects':[hex(x) for x in objects],'service_ids':[hex(x) for x in ids]})
out['initializer_segment']='Actual 0x15cb24..0x15cb9e executed. Original constructor-populated service IDs reproduced in host fixture; platform getter 0x15c506 and logger substituted. No networking.'
out['initializer_branches']=branches
p.write_text(json.dumps(out,indent=2));print(json.dumps(branches))
