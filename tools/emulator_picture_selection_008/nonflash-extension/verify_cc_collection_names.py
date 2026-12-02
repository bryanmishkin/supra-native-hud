"""Execute CcCollection initialization up to native image-load boundaries.
No network, scene rendering or consumer subscription claimed.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
class Cc(Native):
 def __init__(self,code):self.loads=[];super().__init__(code)
 def hook(self,u,addr,size,data):
  if addr==0x232d7c:
   name=u.reg_read(UC_ARM_REG_R3);text=bytes(u.mem_read(name,200)).split(b'\0')[0].decode();idx=bytes(u.mem_read(u.reg_read(UC_ARM_REG_R2),1))[0];side=bytes(u.mem_read(u.reg_read(UC_ARM_REG_R1),1))[0];self.loads.append({'name':text,'pointer':hex(name),'index':idx,'side':side});u.reg_write(UC_ARM_REG_R0,1)
  elif addr in (0x2de392,0x3006000):u.reg_write(UC_ARM_REG_R0,0)
  elif addr in (0x19fd02,0x226624):u.reg_write(UC_ARM_REG_R0,0x3007000)
  else:return super().hook(u,addr,size,data)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
rows=[]
for sentinel in (0x01000008,0x01000009):
 n=Cc(code);obj=0x3009000;vt=0x300a000;n.words(obj,vt);n.words(vt+0x8c,0x3006001)
 for off in range(0x70,0x98,4):n.words(obj+off,sentinel)
 globalptr=struct.unpack_from('<I',code,0x2313f8-65536)[0];n.words(globalptr+4,0x3008000);n.u.mem_write(0x3008012,b'\1')
 n.call(0x2312e9,obj)
 assert len(n.loads)==10 and all(x['name'].startswith('Imports#ki#ki_CcCollection#') for x in n.loads)
 assert [x['index'] for x in n.loads]==[0,0,1,1,2,2,3,3,4,4]
 rows.append({'preseeded_numeric_id':hex(sentinel),'loads':n.loads})
assert rows[0]['loads']==rows[1]['loads']
mapping=[]
n=Cc(code);obj=0x3009000
for value in list(range(3000))+[0x01000008,0x01000009,0xffffffff]:
 n.u.mem_write(obj+0x6a,b'\0'*5);n.call(0x232c29,obj,value)
 flags=list(n.u.mem_read(obj+0x6a,5))
 if any(flags):mapping.append({'input':value,'flags':flags})
assert [x['input'] for x in mapping]==[14,15,18,19,811]
events=[]
n.u.mem_map(0x25c0000,0x10000)
provider_global=struct.unpack_from('<I',code,0x2d21a0-65536)[0];n.words(provider_global,0x688f38)
for primary in (0,14,15,18,19,811):
 data=0x300b000;n.u.mem_write(data,struct.pack('<8H',primary,14,15,18,19,811,0,0));n.u.mem_write(obj+0x68,b'\0'*8);n.loads.clear()
 n.call(0x232b57,obj,0x151,data)
 events.append({'primary':primary,'visibility_flags':list(n.u.mem_read(obj+0x6a,5)),'dirty':bytes(n.u.mem_read(obj+0x6f,1))[0],'image_load_calls':len(n.loads)})
 assert not n.loads
r={'native_event_handler':'0x232b56','internal_event':'0x151','event_cases':events,'message_flag_mapper':'0x232c28','message_cases':3003,'accepted_message_flags':mapping,'passed':True,'image_sha256':SHA,'entry':'0x2312e8','native_loader_boundary':'0x232d7c','cases':rows,'scope':'Native initialization selects and overwrites ten fixed named assets (five per side). Logging, node lookup/conversion and final virtual callback modeled; image-loading boundary observed, not executed. No externally supplied model, admitted RIC image, rendering, HUD routing, warning arbitration or geometric bound proven.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(rows),'names_per_case':10}))
