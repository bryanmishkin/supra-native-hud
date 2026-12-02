"""Native CBS provider -> publication segment -> consumer. No wire admission claimed."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
class Fixture(Native):
 def hook(self,u,addr,size,data):
  if addr==0x191178:
   self.event=u.reg_read(UC_ARM_REG_R1);self.pointer=self.word(u.reg_read(UC_ARM_REG_R0));u.reg_write(UC_ARM_REG_PC,0x31ff000);return
  return super().hook(u,addr,size,data)
n=Fixture(code);n.u.mem_map(0x25c0000,0x10000);n.call(0x2d2109)
assert n.word(0x25c5b88)==0x688e14
rows=[]
for selector in list(range(256))+[0x01000008,0x01000009,0xffffffff]:
 n.words(0x31fe024,selector);n.call(0x2c8f9b)
 assert n.event==0x15e
 obj=0x3009000;data=0x300a000;n.u.mem_write(obj,b'\0'*128);n.words(data,n.pointer);n.call(0x225823,obj,n.event,data)
 assert n.word(obj+0x2c)==n.pointer and n.u.mem_read(obj+0x18,1)==b'\1'
 row={'selector':selector,'pointer':hex(n.pointer)}
 if n.pointer:
  w,h,length,unused,pixels=struct.unpack('<4HI',n.u.mem_read(n.pointer,12));row.update(width=w,height=h,length=length,pixels=hex(pixels));assert 0x10000<=n.pointer<0x10000+len(code)
 rows.append(row)
n.call(0x3fdc67,0x15e,0x300b000); mapped=n.word(0x300b000);assert mapped!=0x15e
r={'external_enum_0x15e_maps_to_internal':hex(mapped),'passed':True,'sha256':SHA,'native_initializer':'0x2d2108','provider_global':'0x25c5b88','provider_table':'0x688e14','getter':'0x2def12','producer_segment':'0x2c8f9a..0x2c8fa8','publication_boundary':'0x191178','consumer':'0x225822','cases':rows,'scope':'Actual initialized stock provider and producer segment executed; publication intercepted, then actual consumer invoked separately with resulting pointer. Full model producer and dispatcher not executed. No external command, rendered scene, or custom bitmap injection claimed.'}
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(rows),'nonzero':sum(x['pointer']!='0x0' for x in rows),'sizes':sorted(set((x['width'],x['height']) for x in rows if 'width'in x))}))
