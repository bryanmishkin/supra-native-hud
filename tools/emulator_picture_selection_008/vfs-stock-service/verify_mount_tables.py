"""Execute stock mount encoder table selection, stopping before error logging.
No service is supplied or emulated, and no original input file is changed.
"""
import argparse,hashlib,json
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('--decoded',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
rows=[]
for fn,entry,table,unsupported in [('5ffc-49800000.bin',0x1eac2,0xc56178,0x1eb28),('5ffc-49490000.bin',0x2252a,0x3d214,0x22590)]:
 b=(a.decoded/fn).read_bytes();u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);trace=[]
 def hook(uc,pc,size,data):
  trace.append(hex(pc))
  if pc==unsupported:uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook);u.emu_start(entry|1,unsupported+2,count=16)
 row={'file':fn,'sha256':hashlib.sha256(b).hexdigest(),'entry':hex(entry),'mount_encoder_table':hex(table),'first_pointer':int.from_bytes(u.mem_read(table,4),'little'),'exit':hex(u.reg_read(UC_ARM_REG_PC)),'trace':trace}
 assert row['first_pointer']==0 and u.reg_read(UC_ARM_REG_PC)==unsupported
 rows.append(row)
r={'scope':'Original instructions traverse stock linked mount-encoder lists; both lists are empty. No OS service, mount, network transfer or receiver impossibility is inferred. No dynamic initializer/writer coverage claimed.','results':rows};a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
