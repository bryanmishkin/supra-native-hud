"""Execute remaining generic named-image helper through native lookup.
Binding is observed at its boundary; no GPU render or external entry claimed.
"""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA,NAME,make_package,WIDTH,HEIGHT
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
class Helper(Native):
 def __init__(self,code):self.binds=[];super().__init__(code)
 def hook(self,u,addr,size,data):
  if addr in (0x10f1f8,0x10f1a0):
   u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  if addr==0x365b48:
   bitmap=u.reg_read(UC_ARM_REG_R1);self.binds.append({'wrapper':hex(u.reg_read(UC_ARM_REG_R0)),'bitmap':hex(bitmap),'release_callback':hex(u.reg_read(UC_ARM_REG_R2)),'dimensions':[self.word(bitmap+0x18),self.word(bitmap+0x1c)],'rgba_sha256':hashlib.sha256(bytes(u.mem_read(self.word(bitmap+0x14),WIDTH*HEIGHT*4))).hexdigest()});u.reg_write(UC_ARM_REG_R0,1);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,addr,size,data)
n=Helper(code);manager,owner,name,wrapper=0xd12a80,0x3009000,0x3003000,0x300b000;n.words(0xd0e368,1);n.words(manager,0,owner,0,8,0x300a000);n.u.mem_write(name,NAME+b'\0');provider=0x29ce6c8;n.words(provider+0x1c,0xabf634);n.words(provider+0x98,3,manager)
n.words(0xd38dbc,1,0,0,0x484bb4)
context=0x300c000;args=0x300d000;n.words(args,name,context)
package,raw,pixels=make_package(0);stream,address=0x3001000,0x4000000;n.u.mem_write(address,package);n.call(0x2fa718,stream,address)
n.call(0x365af4,0x300e000);wrapper=n.word(0x300e000)
n.call(0x306aa0,wrapper,args)
entry=n.word(context+4);assert entry and n.word(entry+0x18)==0x306b98
n.call(0x121420,wrapper,0xd38dbc);assert n.word(n.u.reg_read(UC_ARM_REG_R0))==entry
missing_result=n.call(0x2e48c0,context,0)[0];assert not n.binds
n.call(0x121420,wrapper,0xd38dbc);assert n.word(n.u.reg_read(UC_ARM_REG_R0))==entry
n.call(0x2e5bf8,manager,owner,stream);assert not n.binds
result=n.call(0x2e48c0,context,0)[0]
assert len(n.binds)==1 and n.binds[0]['rgba_sha256']==hashlib.sha256(pixels).hexdigest()
n.call(0x121420,wrapper,0xd38dbc);assert n.word(n.u.reg_read(UC_ARM_REG_R0))==0
n.call(0x2e9dec,provider,name,1);n.call(0x2e5c88,manager,owner,stream)
package,_,_=make_package(1);n.u.mem_write(address,package);n.call(0x2fa718,stream,address);n.call(0x2e5bf8,manager,owner,stream);n.call(0x2e48c0,context,0);assert len(n.binds)==1 and all(n.word(context+i)==0 for i in (0,4,8))
r={'replacement_did_not_requeue_completed_entry':True,'passed':True,'image_sha256':SHA,'constructor':'0x306aa0','entry':hex(entry),'queue_step':'0x2e48c0','dispatcher':'0x2e4a80','missing_result':missing_result,'loaded_result':result,'queue_after_success':[n.word(context+i) for i in (0,4,8)],'native_callback':'0x306a18 -> 0x306b98','binding_boundary':n.binds[0],'property_detached_after_success':True,'missing_package_retains_pending_entry':True,'register_did_not_synchronously_bind':True,'scope':'Actual constructor queues entry with copied name; native virtual dispatcher invokes callback, decodes registered package, and removes reload ownership on success. Native wrapper constructor; synthetic local context, native package registration; GPU binding boundary modeled. No external admission or autonomous scheduling demonstrated.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
