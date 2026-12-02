"""Native replacement does not imply mutation of an already decoded image.

Synthetic admitted RIC service and a retained native-decoded buffer. No GPU,
scene binding or external transport is supplied or claimed.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_perf_resource_008 import Resource,SERVICE,APP,CONTROLLER,ARGS,SOURCE,IMAGE_ID
from verify_hud_asset_package_008 import SHA,WIDTH,HEIGHT
from verify_hud_perf_bitmap_008 import render
from ric_rle32 import encode_bgra
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_PC,UC_ARM_REG_LR
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
class Retained(Resource):
 def __init__(self,code):
  self.watched=[];self.retained=None;self.overlap=[];super().__init__(code);self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
 def write(self,u,access,addr,size,value,data):
  if self.retained and addr<self.retained+WIDTH*HEIGHT*4 and addr+size>self.retained:self.overlap.append([hex(addr),size])
 def hook(self,u,address,size,data):
  if address in (0x365b48,0x365bd0,0x365ce0,0x19fcfc,0x2e5bf8,0x2e9de4):self.watched.append(hex(address))
  if address==0x2d420c:
   count=u.reg_read(UC_ARM_REG_R0);assert count==WIDTH*HEIGHT*4
   ptr=self.heap;self.heap+=count+16;u.reg_write(UC_ARM_REG_R0,ptr);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,address,size,data)
n=Retained(code);word=lambda x:struct.unpack_from('<I',code,x-65536)[0];stride,source_offset=word(0x2bf800),word(0x2bc7ac)
n.words(APP,0x619cc0);n.words(APP+0x110,0x3020000,CONTROLLER);n.words(CONTROLLER,0x61af38);n.u.mem_write(SERVICE+0x58,b'\1');n.words(SERVICE+0x5c,200,APP);n.words(SERVICE+0x68,0x3030000)
for i in range(10):n.words(CONTROLLER+0x49c+i*stride+0x1c,0x14000)
pixels=[render(i).tobytes('raw','BGRA') for i in (0,1)];encoded=[encode_bgra(x) for x in pixels]
def upload(k):
 data=encoded[k];n.words(ARGS,200,IMAGE_ID,1);n.words(SOURCE+0x20,len(data));n.u.mem_write(SOURCE+0x24,data);n.words(0x31fe000,SOURCE-source_offset)
 assert n.call(0x1a9be3,SERVICE,ARGS,ARGS+4,ARGS+8)[0]==0
 return n.call(0x2beec9,CONTROLLER,IMAGE_ID)[0]
def decode(slot):
 n.words(0x31fe000,1,slot+0x20);return n.call(0x2d4861,WIDTH,HEIGHT,n.word(slot+0x18),0)[0]
slot=upload(0);initial=decode(slot);assert bytes(n.u.mem_read(initial,len(pixels[0])))==pixels[0];n.retained=initial;rows=[]
for i in range(8):
 k=(i+1)%2;n.watched.clear();n.overlap.clear();slot=upload(k)
 assert bytes(n.u.mem_read(slot+0x20,n.word(slot+0x18)))==encoded[k]
 assert bytes(n.u.mem_read(initial,len(pixels[0])))==pixels[0]
 assert not n.overlap and not n.watched
 new=decode(slot);assert new!=initial and bytes(n.u.mem_read(new,len(pixels[k])))==pixels[k]
 rows.append({'variant':'AB'[k],'registry_replaced':True,'retained_A_unchanged':True,'retained_buffer_writes':len(n.overlap),'watched_render_or_binding_entries':list(n.watched),'explicit_native_redecode_matches':True})
n.words(ARGS,200,IMAGE_ID);assert n.call(0x1a9ecd,SERVICE,ARGS,ARGS+4)[0]==0;assert n.call(0x2beec9,CONTROLLER,IMAGE_ID)[0]==0
assert bytes(n.u.mem_read(initial,len(pixels[0])))==pixels[0]
r={'passed':True,'image_sha256':SHA,'cases':rows,'resource_removed':True,'retained_decoded_pixels_survive_resource_removal':True,'scope':'Synthetic admitted Guidance service; native upload, registry replacement/removal, and RLE decoding execute. Pixel allocator/OS/logging modeled. Retained decoded buffer is not bound to a GPU wrapper or TestBmp. This proves no automatic retained-buffer mutation in this handler path, not absence of downstream listeners or every binding mechanism.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(rows),'resource_removed':True}))
