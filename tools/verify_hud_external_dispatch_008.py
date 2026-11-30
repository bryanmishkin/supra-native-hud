#!/usr/bin/env python3
"""Offline 008 command registry, routing and internal mode switch. No networking."""
from pathlib import Path
import struct,json,hashlib
from unicorn import *
from unicorn.arm_const import *
import argparse
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--image',type=Path,required=True);p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
b=args.image.read_bytes();d=args.data.read_bytes()
assert hashlib.sha256(b).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
assert hashlib.sha256(d).hexdigest()=='bb8aa02a0523f1e1e68c0dbba9ce8e2e4ec9d73903e38c8d9ce27027088da996'
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.mem_map(0xc60000,0x300000);u.mem_write(0xc60000,d);u.mem_map(0x3000000,0x100000)
STOP=0x30ff000
w=lambda a,v:u.mem_write(a,struct.pack('<I',v))
r=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
def string(a):
 out=bytearray()
 for i in range(512):
  c=u.mem_read(a+i,1)[0]
  if not c:return bytes(out)
  out.append(c)
 raise ValueError('unbounded string')
rows=[]
for a in range(0xc560d8,0xc5616c,4):
 p=r(a)
 if not p:break
 rows.append(dict(slot=hex(a),descriptor=hex(p),name=string(r(p)).decode(),handler=hex(r(p+4)&~1)))
assert len(rows)==36 and r(0xc5616c)==0
handlers={int(x['handler'],16) for x in rows};stops=set();seen=[];stubs=[]
def hook(uc,a,size,data):
 if a in stops:
  seen.append(hex(a));uc.emu_stop();return
 if a in (0x394860,0x10dea8,0x157f78,0x13cef2,0x13d1a0):
  stubs.append(hex(a));uc.reg_write(UC_ARM_REG_R0,0);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_CODE,hook)
def call(pc,*args):
 for rg,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):u.reg_write(rg,v)
 u.reg_write(UC_ARM_REG_SP,0x30fe000);u.reg_write(UC_ARM_REG_LR,STOP|1);seen.clear()
 u.emu_start(pc|1,STOP,count=200000)
 assert u.reg_read(UC_ARM_REG_PC)==STOP or seen,hex(u.reg_read(UC_ARM_REG_PC))
 return u.reg_read(UC_ARM_REG_R0)
# The real command lookup and strcmp run. Stop at each effectful command entry.
checks=[];stops.update(handlers)
for row in rows:
 u.mem_write(0x3001000,row['name'].encode()+b'\0');w(0x3002000,0x3001000)
 call(0x167a6,1,0x3002000);assert seen==[row['handler']];checks.append(row['name'])
for cmd in ('loadAsset','registerAsset','selectImage','offline_uploaded_probe'):
 u.mem_write(0x3001000,cmd.encode()+b'\0');w(0x3002000,0x3001000)
 assert call(0x167a6,1,0x3002000)==0xffffffff and not seen
# Parse real routine requests; stop at dispatch boundary rather than execute a handler.
stops.clear();stops.update((0x13e856,0x153ecc));route=[]
mode=r(0x13df08);assert u.mem_read(mode,1)==b'\1'
for value in (1,0):
 u.mem_write(mode,bytes([value]))
 for sid in (0xfe60,0xfe61,0xfe80,0xfe81):
  raw=bytes([0x31,1,sid>>8,sid&255]);u.mem_write(0x3001000,raw);w(0x3002000,0x3001000);u.mem_write(0x3002004,struct.pack('<H',len(raw)))
  call(0x13dcf2,0x3002000)
  expected=0x153ecc if value==0 or sid in (0xfe80,0xfe81) else 0x13e856
  assert seen==[hex(expected)];route.append(dict(mode=value,request=raw.hex(),boundary=seen[0]))
# Native mode transition, including actual internal payload copy and event handler.
stops.clear();u.mem_write(mode,b'\1');payload=bytes([2,0])+bytes(32);u.mem_write(0x3001000,payload)
call(0x13d016,3,len(payload),0x3001000);assert '0x13d1a0' in stubs
call(0x13d0b2,2);assert u.mem_read(mode,1)==b'\0'
report=dict(passed=True,code_sha256=hashlib.sha256(b).hexdigest(),data_sha256=hashlib.sha256(d).hexdigest(),registry=rows,unknown_commands_rejected=4,fallback_registry_initial_pointer=0,dispatch_cases=route,internal_mode_transition=True,mode_address=hex(mode),effect_boundary_stops=True,stubs=sorted(set(stubs)),limits='Offline 008 only. Actual command lookup/strcmp and outer diagnostic parser run. Effectful handlers stop at entry. Mode-change fixture uses internal module1 command3, not an Ethernet command. Thread/graphics initialization, notification and status replies intercepted. No GPU, external transport, live mode change, image upload, warning arbitration or installed-byte equivalence established.')
args.output.write_text(json.dumps(report,indent=2)+'\n');print('PASS',len(rows),'native command lookups, 4 unknown names, 8 diagnostic routes, internal mode transition')
