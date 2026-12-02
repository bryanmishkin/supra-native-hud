"""Execute exact008 CC selector and cache reader with explicit classification stubs.

Classifiers2d2134/2d216c and event delivery/locks are fixture boundaries. Actual
selector branches and cached-byte reads execute native code; no real warning
input, full scene, or HUD ownership is inferred from these signal flags.
"""
import argparse,json,struct,sys
from pathlib import Path
from unicorn.arm_const import *
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();code=a.image.read_bytes()
class CC(Native):
 def __init__(self,supported):
  self.supported=supported;self.events=[];super().__init__(code);self.u.mem_map(0x2300000,0x600000)
 def hook(self,u,pc,size,data):
  if pc in (0x191178,0x19117c):
   event=u.reg_read(UC_ARM_REG_R1);source=u.reg_read(UC_ARM_REG_R0);n=struct.unpack_from('<H',code,0x51cb5c+event*2-65536)[0]
   value=bytes(u.mem_read(source,n));target=struct.unpack_from('<I',code,0x51c05c+event*4-65536)[0]
   if target:u.mem_write(target,value)
   self.events.append(dict(signal=hex(event),bytes=value.hex()))
  elif pc==0x2d2134:u.reg_write(UC_ARM_REG_R0,0)
  elif pc==0x2d216c:u.reg_write(UC_ARM_REG_R0,int(self.supported))
  elif pc not in (0x2de392,0x3a8580,0x3a8698):return super().hook(u,pc,size,data)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
results=[]
for label,id_,mode,supported,wanted in [('none',0,1,True,(0,0)),('normal',123,1,True,(1,0)),('alternate',123,2,True,(0,1)),('unsupported',123,1,False,(0,0))]:
 n=CC(supported);n.call(0x2c91b3,id_,mode,0);observed=[]
 for event in (0x166,0x1fd):
  n.u.mem_write(0x3001000,b'\xff');n.call(0x191185,0x3001000,event);observed.append(bytes(n.u.mem_read(0x3001000,1))[0])
 assert tuple(observed)==wanted,(label,observed)
 results.append(dict(case=label,id=id_,mode=mode,classifier_supported=supported,signal166=observed[0],signal1fd=observed[1],published=n.events))
report=dict(scope=__doc__,receiver_sha256=SHA,results=results);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=[x['case'] for x in results],scope=__doc__),indent=2))
