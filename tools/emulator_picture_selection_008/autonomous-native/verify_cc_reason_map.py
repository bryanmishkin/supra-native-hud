"""Execute exact008 signal/event registration; no state-machine or live input claim.
Native1a0b4a executes; registration1911ee is intercepted to record its arguments.
"""
import argparse,json,sys
from pathlib import Path
from unicorn.arm_const import *
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();off=b.index(b'SE_RESET\0SE_NOACTION\0');names=[]
while True:
 end=b.index(0,off);s=b[off:end]
 if not(s.startswith(b'ev') or s.startswith(b'SE_')):break
 names.append(s.decode());off=end+1
class N(Native):
 def __init__(self):super().__init__(b);self.rows=[]
 def hook(self,u,pc,size,data):
  if pc==0x1911ee:
   x=[u.reg_read(v) for v in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2]]
   value=bytes(u.mem_read(x[2],1))[0] if 65536<=x[2]<65536+len(b) else None
   self.rows.append(x+[value]);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  return super().hook(u,pc,size,data)
n=N();n.call(0x1a0b4b);rows=[]
for signal,event,ptr,value in n.rows:
 name=names[event] if event<len(names) else str(event)
 if signal in (0x165,0x166,0x167) or 'CcHud' in name:rows.append(dict(signal=hex(signal),event=hex(event),name=name,value=value,pointer=hex(ptr)))
assert {r['value']:r['name'] for r in rows if r['signal']=='0x167'}=={0:'evCc_Reason_SM',1:'evCc_Reason_SMRoll',2:'evCc_Reason_CBS',3:'evCc_Reason_BR',4:'evCc_Reason_NEW',5:'evCc_Reason_Repeat',6:'evCc_Reason_P1Roll',8:'evCc_Reason_NONE'}
a.output.write_text(json.dumps({'scope':__doc__,'receiver_sha256':SHA,'rows':rows},indent=2)+'\n');print('Passed native CC reason registration:4=NEW,5=Repeat,6=P1Roll')
