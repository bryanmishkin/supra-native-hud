#!/usr/bin/env python3
"""Execute original scene type switches with explicit resource-cursor fixtures."""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
rows=[]
for entry,end,mode in [(0x31cfe4,0x31d100,'create'),(0x31d100,0x31d294,'apply')]:
 for typ in [0x940,*range(0x941,0x951),0x951]:
  u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0x3000000,0x10000)
  u.mem_write(0x3001000,struct.pack('<5I',0x3002000,0,0,0,0));u.mem_write(0x3003004,struct.pack('<I',typ));u.reg_write(UC_ARM_REG_SP,0x300f000);u.reg_write(UC_ARM_REG_LR,0x300ff00)
  u.reg_write(UC_ARM_REG_R0,0x3001000 if mode=='create' else 0x3004000);u.reg_write(UC_ARM_REG_R1,0x3001000)
  seen=[];intercepts=[]
  def hook(uc,ad,size,data):
   if ad in (0x31c53c,0x31c35c) or (ad==0x309d28 and typ==0x946):
    intercepts.append(hex(ad))
    if ad==0x31c53c:uc.reg_write(UC_ARM_REG_R0,0x3003000)
    uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR));return
   if not entry<=ad<end:
    seen.append(hex(ad));uc.emu_stop()
  u.hook_add(UC_HOOK_CODE,hook);u.emu_start(entry,0x300ff00,count=200)
  rows.append({'mode':mode,'type':hex(typ),'destination':seen[0] if seen else 'return','cursor_intercepts':intercepts})
a.out.with_suffix('.attempt.json').write_text(json.dumps(rows,indent=2)+'\n')
assert [r for r in rows if r['destination']=='0x32ed3c']==[r for r in rows if r['mode']=='create' and r['type']=='0x946']
assert [r for r in rows if r['destination']=='0x32f4ac']==[r for r in rows if r['mode']=='apply' and r['type']=='0x946']
r={'passed':True,'sha256':sha,'rows':rows,'scope':'36 original ARM dispatch executions. Resource cursor31c53c returns fixture record; accessor31c35c returns supplied address. Composite apply cast309d28 explicitly accepts fixture object. Execution stops at selected type implementation or its first cast for other types; no package parsing, named-resource admission, external transport, rendering or firmware changes.'}
a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
