"""Execute original asset-stage event gates; no external admission is asserted."""
import argparse,hashlib,json,sys
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_PC,UC_ARM_REG_LR
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'autonomous-native'))
from verify_package_population import Fixture,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
class Stage(Fixture):
 def __init__(self,b):self.subscriptions=[];self.timers=[];super().__init__(b)
 def hook(self,u,pc,size,data):
  if pc==0x1911e6:
   self.subscriptions.append({'event':hex(u.reg_read(UC_ARM_REG_R0)),'callback':hex(u.reg_read(UC_ARM_REG_R1))});u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  if pc==0x1ab2f0:
   self.timers.append({'state':hex(u.reg_read(UC_ARM_REG_R0))});u.mem_write(u.reg_read(UC_ARM_REG_R0),b'\xff');u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,pc,size,data)
f=Stage(b);u=f.u;state=0x242aac8;vector=0x9001000;value=0x9002000
u.mem_write(0x20529e5,b'\1');f.call(0x2b7377)
plan=f.word(state+0x14);assert plan==0x619444
f.put(vector,0x9003000,f.word(plan),1,0x9004000,f.word(plan+8),1)
f.call(0x193f25,vector,2);f.call(0x2b6fa5,0x12c,0)
rows=[]
def snapshot(label):
 rows.append({'label':label,'stage':u.mem_read(state+1,1)[0],'index':u.mem_read(state+0x13,1)[0],'count':u.mem_read(state+0x10,1)[0],'registrations':list(f.registrations),'publications':list(f.pubs)})
def stage(v):u.mem_write(value,bytes([v]));f.call(0x2b6fa5,0x153,value)
snapshot('after-native-init-and-source-publication');assert len(f.registrations)==1
stage(1);snapshot('factory-stage-one');assert len(f.registrations)==2
stage(2);snapshot('factory-stage-two');assert len(f.registrations)==2
for v in (0,1,2,255):stage(v);f.call(0x2b6fa5,0x12e,0);snapshot('completed-plan-stage-'+str(v));assert len(f.registrations)==2
# Native initialization (not direct state reset) restores original plan. No external
# service selecting this initializer is assumed.
f.call(0x2b7377);f.call(0x2b6fa5,0x12c,0);stage(1);snapshot('native-reinitialization');assert len(f.registrations)==4
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native
m=Native(b);m.words(0x300b000,0xa5a5a5a5);mapped=m.call(0x3fdc67,0x153,0x300b000)[0];assert mapped==0 and m.word(0x300b000)==0xa5a5a5a5
r={'external_enum_0x153_mapping':{'accepted':False,'output_untouched':True},'image_sha256':SHA,'native_initializer':'0x2b7376','native_callback':'0x2b6fa4','original_plan':hex(plan),'subscriptions':f.subscriptions,'timer_boundaries':f.timers,'states':rows,'passed':True,'external_admission_proven':False,'scope':'Original native initialization, source-list setter, stage callback and planner. Synthetic named memory source pointers, initialized publication prerequisite, TLS/logging/event bus and registration boundaries modeled. Timer scheduling is explicitly substituted with an unavailable timer handle. No package parser, graphics, service transport or externally requested reinitialization runs.'};a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'states':[(x['label'],x['index'],len(x['registrations'])) for x in rows],'subscriptions':f.subscriptions,'timers':len(f.timers)}))
