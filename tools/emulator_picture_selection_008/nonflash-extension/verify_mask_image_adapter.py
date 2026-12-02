"""Native scene-property adapter forwarding. Loader interception is explicit."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
class Fixture(Native):
 def hook(self,u,addr,size,data):
  if addr==0x302ed8:
   name=u.reg_read(UC_ARM_REG_R1);self.seen.append({'name_pointer':hex(name),'name':bytes(u.mem_read(name,100)).split(b'\0')[0].decode(),'provider_argument':u.reg_read(UC_ARM_REG_R2)})
   u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  return super().hook(u,addr,size,data)
n=Fixture(b);name=0x3009000;n.u.mem_write(name,b'Imports#offline#MaskImage\0');rows=[]
for entry,meta in [(0x1ca4d7,0x54c5e4),(0x212f83,0x572c44)]:
 n.seen=[];n.call(entry,0x300a000,0x300b000,name);assert len(n.seen)==1 and n.seen[0]['provider_argument']==0
 string=n.word(meta+4);typename=bytes(n.u.mem_read(string,200)).split(b'\0')[0].decode();assert 'CdaMaskImage' in typename
 rows.append({'entry':hex(entry),'metadata':hex(meta),'type':typename,'forwarded':n.seen[0]})
r={'passed':True,'sha256':SHA,'cases':rows,'scope':'Native adapter forwarding and failure cleanup execute. Actual typed loader302ed8 is intercepted with failure; no package resolution, property assignment, rendering or external admission is claimed. Metadata proves these entries adapt the MaskImage scene property, not external command payloads.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(rows)}))
