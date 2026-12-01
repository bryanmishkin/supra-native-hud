"""Offline voice text-cache lookup probe; synthetic inputs only."""
from pathlib import Path
import sys,hashlib,json,argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--image',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args()
from verify_hud_asset_package_008 import Native,SHA
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_PC,UC_ARM_REG_LR
code=args.image.read_bytes()
assert hashlib.sha256(code).hexdigest()==SHA
class Lab(Native):
 def hook(self,u,a,size,data):
  if a==0x2b3c68:
   u.reg_write(UC_ARM_REG_R0,0x3000000);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  if a==0x2de392:
   u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
  super().hook(u,a,size,data)
n=Lab(code);table=0x3000000+0xc8260
n.words(table,0x03000062);n.u.mem_write(table+4,'BOOST'.encode('utf-16le')+b'\0\0')
rows=[]
for rid in [0x03000062,0x01000008,0xffffffff]:
 result=n.call(0x2b3371,0x3001000,rid)[0]
 assert result==(table+4 if rid==0x03000062 else 0)
 rows.append({'resource':hex(rid),'result':hex(result)})
report={'passed':True,'code_sha256':SHA,'lookup':'0x2b3370','synthetic_text_cache_offset':'0xc8260','stride':68,'entries':30,'cases':rows,'limits':'Local native lookup with intercepted interface getter and logger; only synthetic text cache populated. Not an external rendering proof.'}
args.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
