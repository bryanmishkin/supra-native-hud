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
  if addr==0x365b48:
   bitmap=u.reg_read(UC_ARM_REG_R1);self.binds.append({'wrapper':hex(u.reg_read(UC_ARM_REG_R0)),'bitmap':hex(bitmap),'release_callback':hex(u.reg_read(UC_ARM_REG_R2)),'dimensions':[self.word(bitmap+0x18),self.word(bitmap+0x1c)],'rgba_sha256':hashlib.sha256(bytes(u.mem_read(self.word(bitmap+0x14),WIDTH*HEIGHT*4))).hexdigest()});u.reg_write(UC_ARM_REG_R0,1);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,addr,size,data)
n=Helper(code);manager,owner,name,wrapper=0xd12a80,0x3009000,0x3003000,0x300b000;n.words(0xd0e368,1);n.words(manager,0,owner,0,8,0x300a000);n.u.mem_write(name,NAME+b'\0');provider=0x29ce6c8;n.words(provider+0x1c,0xabf634);n.words(provider+0x98,3,manager);rows=[]
for variant in (0,1):
 package,raw,pixels=make_package(variant);stream,address=0x3001000,0x4000000;n.u.mem_write(address,package);n.call(0x2fa718,stream,address);n.call(0x2e5bf8,manager,owner,stream);n.binds.clear()
 result=n.call(0x306b98,wrapper,name)[0];assert result==1 and len(n.binds)==1
 assert n.binds[0]['rgba_sha256']==hashlib.sha256(pixels).hexdigest();assert bytes(n.u.mem_read(wrapper+0x14,1))==b'\1';assert n.binds[0]['release_callback']=='0x306b94'
 rows.append({'variant':'AB'[variant],'native_helper_return':result,'binding_boundary':n.binds[0]})
 n.call(0x2e9dec,provider,name,1);n.call(0x2e5c88,manager,owner,stream);n.binds.clear();assert n.call(0x306b98,wrapper,name)[0]==0 and not n.binds
r={'passed':True,'image_sha256':SHA,'native_entry':'0x306b98','provider_getter':'0x2eb32c','native_named_lookup':'0x2e9de4','cases':rows,'after_removal_lookup_fails':True,'scope':'Native generic helper, provider getter, package registration/name lookup/decompression/bitmap construction/cache eviction/removal execute. Actual image binding0x365b48 is intercepted and reported, returning success; GPU, brush attachment, external service, factory coexistence and full display rendering are not executed. Synthetic initialized provider/manager and package; OS support modeled.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(rows)}))
