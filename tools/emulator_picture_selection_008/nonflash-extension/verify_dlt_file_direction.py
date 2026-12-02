"""Resolve the native 'file plugin' candidate without network/receiver changes.

Runs exact008 file-data chunk emitter with synthetic source bytes. Logging,
credit availability, checksum and sleep are observation/support boundaries.
"""
import argparse,hashlib,json,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_SP,UC_ARM_REG_PC,UC_ARM_REG_LR
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
class FileDirection(Native):
 def __init__(self,code):
  self.records=[];self.asset_entries=[];super().__init__(code)
 def hook(self,u,address,size,data):
  if address in (0x2e5bf8,0x193f24,0x2fa030,0x2e9de4):self.asset_entries.append(hex(address))
  if address not in (0x1820c0,0x2de9c0,0x39dc30,0x2de392):return super().hook(u,address,size,data)
  self.intercepts[hex(address)]+=1
  if address==0x2de392:
   sp=u.reg_read(UC_ARM_REG_SP);length=self.word(sp+0x20);pointer=self.word(sp+0x1c)
   assert self.word(sp+0x18)==0x12 and pointer==0xd122c4
   self.records.append(dict(chunk=self.word(sp+0x14),bytes=length,pointer=hex(pointer),sha256=hashlib.sha256(bytes(u.mem_read(pointer,length))).hexdigest(),data=bytes(u.mem_read(pointer,length)).hex(),tag=bytes(u.mem_read(self.word(sp+4),4)).decode()))
  u.reg_write(UC_ARM_REG_R0,1 if address==0x2de9c0 else 0)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
rows=[]
for count in (64,1980,1981,4096):
 n=FileDirection(b);source=bytes((i*17+3)&255 for i in range(count));n.u.mem_write(0x3009000,source)
 n.call(0x2ded31,0x3008000,0x3009000,count,0)
 assert b''.join(bytes.fromhex(x['data']) for x in n.records)==source
 assert all(x['tag']=='FLDA' for x in n.records) and not n.asset_entries
 for x in n.records:del x['data']
 rows.append(dict(source_bytes=count,chunks=n.records,asset_entries=n.asset_entries,intercepts=dict(n.intercepts)))
r=dict(image_sha256=SHA,cases=rows,scope='Native 2ded30 chunk emitter reads caller-provided source bytes and copies them into a DLT log-data buffer, emits FLDA records. Logging transport, credit, checksum and sleep modeled. Native loop and memory copies execute. No file read/write, asset registration, external upload, receiver extension admission or HUD binding proved. This identifies an outbound diagnostics exporter, not an inbound asset-loader endpoint.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
