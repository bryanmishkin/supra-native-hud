#!/usr/bin/env python3
"""Execute the original HU package controller against modeled QNX boundaries.
No QNX server or receiver is contacted. Synthetic package data only.
"""
import argparse,json,struct,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *

def run(path,action):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);e=ELFFile(path.open('rb'));u.mem_map(0x100000,0x10000)
 for s in e.iter_segments():
  if s['p_type']=='PT_LOAD':u.mem_write(s['p_vaddr'],s.data())
 u.mem_map(0x200000,0x10000);u.mem_map(0x300000,0x10000);u.mem_map(0x400000,0x1000)
 syms={s.name:s['st_value'] for s in e.get_section_by_name('.dynsym').iter_symbols()};imp={v:k for k,v in syms.items() if v and k in ['getopt','memcpy','strcpy','strlen','open','close','devctl','strcmp','puts','printf','strtoul']}
 u.mem_write(0x200000,b'DEMO\0');u.mem_write(syms['optarg'],struct.pack('<I',0x200000));u.reg_write(UC_ARM_REG_SP,0x30f000);u.reg_write(UC_ARM_REG_LR,0x400000);u.reg_write(UC_ARM_REG_R0,1);u.reg_write(UC_ARM_REG_R1,0x200100)
 calls=[];n=0
 def string(a):
  b=bytearray()
  while True:
   c=bytes(u.mem_read(a+len(b),1))
   if c==b'\0':return b.decode(errors='replace')
   b+=c
 def hook(uc,pc,size,_):
  nonlocal n
  if pc==0x400000:uc.emu_stop();return
  if pc not in imp:return
  name=imp[pc];a=[uc.reg_read(x) for x in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]];v=0
  if name=='getopt':v=ord(action) if n==0 and action!='v' else 0xffffffff;n+=1
  elif name=='memcpy':uc.mem_write(a[0],bytes(uc.mem_read(a[1],a[2])));v=a[0]
  elif name=='strcpy':uc.mem_write(a[0],string(a[1]).encode()+b'\0');v=a[0]
  elif name=='strlen':v=len(string(a[0]))
  elif name=='strcmp':v=0 if string(a[0])==string(a[1]) else 1
  elif name=='open':calls.append({'call':name,'path':string(a[0]),'flags':a[1]});v=10+len(calls)
  elif name=='devctl':
   row={'call':name,'command':hex(a[1]),'size':a[3],'input':bytes(uc.mem_read(a[2],a[3])).hex()};calls.append(row)
   if a[1]==0xc0480507:uc.mem_write(a[2],struct.pack('<ii',0,7)+b'DEMO\0'+bytes(59))
   elif a[1]==0xc0080508:uc.mem_write(a[2],struct.pack('<ii',0,0))
   elif a[1] in [0x400c0501,0x400c0502]:uc.mem_write(a[2],struct.pack('<iii',1,0,0))
  uc.reg_write(UC_ARM_REG_R0,v);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 u.hook_add(UC_HOOK_CODE,hook);u.emu_start(syms['main'],0x400004,count=100000)
 assert u.reg_read(UC_ARM_REG_PC)==0x400000
 assert [x['path'] for x in calls if x['call']=='open']==['/dev/starter/version','/dev/starter/start']
 cmds=[x for x in calls if x['call']=='devctl']
 expected={'v':['0x400c0501','0x400c0502'],'e':['0xc0480507','0x800c050f'],'s':['0xc0480507','0x800c050f'],'q':['0xc0480507','0xc0080508'],'c':['0xc0480507','0xc0080508']}
 assert [x['command'] for x in cmds]==expected[action]
 if action in ['e','s']:assert struct.unpack('<iii',bytes.fromhex(cmds[-1]['input']))==(0,7,2 if action=='e' else 3)
 return {'action':action,'calls':calls,'return':u.reg_read(UC_ARM_REG_R0),'contract_assertions_passed':True}
p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();r={'sha256':hashlib.sha256(a.binary.read_bytes()).hexdigest(),'boundary':'Original main instructions; libc, getopt, QNX open/devctl modeled; synthetic package DEMO; not live server or receiver execution','cases':[run(a.binary,x) for x in ['v','e','s','q','c']]};a.out.write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
