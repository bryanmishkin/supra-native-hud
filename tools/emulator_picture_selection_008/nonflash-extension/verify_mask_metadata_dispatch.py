"""Native scene-property adapter forwarding. Loader interception is explicit."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
class Fixture(Native):
 def hook(self,u,addr,size,data):
  if addr==0x32f89c:
   u.reg_write(UC_ARM_REG_PC,0x31ff000);return
  if addr==0x302ed8:
   name=u.reg_read(UC_ARM_REG_R1);self.seen.append({'name_pointer':hex(name),'name':bytes(u.mem_read(name,100)).split(b'\0')[0].decode(),'provider_argument':u.reg_read(UC_ARM_REG_R2)})
   u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  return super().hook(u,addr,size,data)
n=Fixture(b);n.u.mem_map(0x2390000,0x100000)
name=0x3009000;composite=0x300a000;key=0x300b000;value=0x300c000;target=0x300d000
n.u.mem_write(name,b'/Bitmap:Imports#offline#MaskImage\0');n.u.mem_write(key,b'MaskAlias\0');n.words(value,0,0,0,0);n.words(value+32,key)
descriptor=n.call(0x1fd0e5)[0];assert n.word(descriptor+4)==0x54c5ac
node=n.call(0x309300,composite+0x1a8,value+32,value)[0];n.words(node+8,target,key,0,descriptor)
n.seen=[];result=n.call(0x308e28,composite,key,name)[0];assert result==0 and len(n.seen)==1
# Execute the actual serialized-composite caller's virtual dispatch segment.
# Parsed record registers are fixture inputs; the parser/transport are not modeled.
n.words(composite+4,0xac1800)
n.u.reg_write(UC_ARM_REG_R9,composite);n.u.reg_write(UC_ARM_REG_R8,key);n.u.reg_write(UC_ARM_REG_R7,0)
n.call(0x32f880,name-2)
assert len(n.seen)==2 and n.seen[1]==n.seen[0]
r={'serialized_caller_segment':'0x32f880 -> 0x32f898', 'serialized_caller_forwarding_verified':True, 'passed':True,'sha256':SHA,'descriptor_getter':'0x1fd0e4','descriptor':hex(descriptor),'native_dispatcher':'0x308e28','adapter':'0x1ca4d6','forwarded':n.seen[0],'scope':'Actual metadata descriptor initialization, native map insertion/lookup, composite property dispatcher, adapter forwarding/failure cleanup execute. Map entry contains fixture local target/descriptor. Typed loader boundary returns modeled failure. Also executes actual serialized-composite caller virtual dispatch at32f880 with parsed record registers supplied locally. No external ingress, composite parser execution, actual scene target assignment, rendering or successful load claimed.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
