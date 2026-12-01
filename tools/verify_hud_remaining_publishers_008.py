#!/usr/bin/env python3
"""Execute remaining publisher candidates without modifying receiver code.

RAM fixtures and callback responses are synthetic. This is a bounded event-ID
check, not a complete emulator run or external-interface proof.
"""
from pathlib import Path
import sys,json,struct,argparse,hashlib
parser=argparse.ArgumentParser(description='Bounded native publisher replay; synthetic state, no car IO.')
parser.add_argument('--image',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args_cli=parser.parse_args()
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
code=args_cli.image.read_bytes()
assert hashlib.sha256(code).hexdigest()==SHA, 'requires exact 008 main image'
class Replay(Native):
 def __init__(self,fill):
  self.events=[];self.reads=[];self.fill=fill;super().__init__(code)
  self.u.mem_map(0x2300000,0x600000)
 def hook(self,u,a,s,d):
  if a in (0x191178,0x19117c):
   self.events.append({'site':hex((u.reg_read(UC_ARM_REG_LR)&~1)-4),'event':hex(u.reg_read(UC_ARM_REG_R1))})
  elif a==0x191184:
   e=u.reg_read(UC_ARM_REG_R1);n=struct.unpack_from('<H',code,0x51cb5c+e*2-0x10000)[0];assert 0<n<256
   self.reads.append((hex(e),n));u.mem_write(u.reg_read(UC_ARM_REG_R0),bytes([self.fill])*n)
  elif a in (0x2d2134,0x2d216c,0x2d2194):u.reg_write(UC_ARM_REG_R0,int(bool(self.fill)))
  elif a!=0x2de392:return super().hook(u,a,s,d)
  self.intercepts[hex(a)]+=1;u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
results=[]
for entry,args in [(0x2c91b3,(0,0,0)),(0x2c91b3,(1,1,1)),(0x2cef49,(1,0x3001000)),(0x2cf2a3,(0x21b,0x3001000)),(0x2d033f,()),(0x2ccecf,(1,0x3001000)),(0x2c7cc5,()),(0x2d1873,()),(0x1aadc1,(0,)),(0x1aadc1,(1,)),(0x2cc95f,(0x92,0x3001000)),(0x2cc95f,(0xf2,0x3001000)),(0x2cc95f,(0xa0,0x3001000))]:
 for fill in [0,1,2,255]:
  n=Replay(fill);n.u.mem_write(0xc809b0+0x2a,b'\1');n.u.mem_write(0xc809b0+13,bytes([fill])*4);n.u.mem_write(0x25bcf98+2,b'\1\0');n.u.mem_write(0x25bcf6c+9,b'\1');n.u.mem_write(0x3001000,bytes([fill])*256);error=None
  try:
   n.call(entry,*args)
   if entry==0x2c91b3:n.call(entry,*args)
  except Exception as e:error=str(e)
  r=dict(entry=hex(entry),args=args,fill=fill,events=n.events,reads=n.reads,error=error,intercepts=dict(n.intercepts));results.append(r);print(hex(entry),fill,len(n.events),error,flush=True)
for mode in range(16):
 for fill in (0,1,2,255):
  n=Replay(fill);n.u.mem_write(0xc809b0+0x2a,bytes([mode]));n.call(0x2d1873)
  results.append(dict(entry='0x2d1873',mode=mode,fill=fill,events=n.events,reads=n.reads,error=None,intercepts=dict(n.intercepts)))
for ident in range(256):
 for fill in (0,1,2,255):
  n=Replay(fill);n.u.mem_write(0x3001000,bytes([fill])*256);n.call(0x2cc95f,ident,0x3001000)
  results.append(dict(entry='0x2cc95f',args=[ident,0x3001000],fill=fill,events=n.events,reads=n.reads,error=None,intercepts=dict(n.intercepts)))
expected_sites=['0x1aadee', '0x2c7dd8', '0x2c7dea', '0x2c7dfe', '0x2c7e0c', '0x2c7e1c', '0x2c7e2c', '0x2c7e3a', '0x2c7e4a', '0x2c91dc', '0x2c9202', '0x2c920c', '0x2cc980', '0x2ccfe8', '0x2cf152', '0x2cf164', '0x2cf176', '0x2cf18e', '0x2cf3e2', '0x2d05f8', '0x2d19a8', '0x2d1a5c', '0x2d1b74', '0x2d1baa']
observed_sites={e["site"] for r in results for e in r["events"]}
assert set(expected_sites)<=observed_sites
assert len(results)==1140 and all(r['error'] is None for r in results)
assert not any(int(e['event'],16) in {0x1ee,*range(0x12a,0x12f)} for r in results for e in r['events'])
args_cli.output.write_text(json.dumps(dict(image_sha256=SHA,cases=results,passed=True,car_ready=False,limits='Synthetic RAM and event reads; event delivery, logging, and three configuration callbacks intercepted. All 24 prior candidate sites reached across these cases, not all paths or inputs. No external selector, video frame or full-area rendering proven.'),indent=2)+'\n')
