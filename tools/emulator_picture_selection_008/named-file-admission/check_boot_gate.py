"""Execute the unchanged boot application's legacy-source gate, without OS calls."""
import argparse, hashlib, json
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();result={'scope':'Bounded execution of original instructions after the boot-mode query. Query result is supplied, no OS service or external transport is modeled. This tests only this startup branch, not all possible callers.', 'sha256':hashlib.sha256(b).hexdigest(),'cases':[]}
for status in (0,1,2,0xffffffff):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)&~4095);u.mem_write(0x10000,b);u.reg_write(UC_ARM_REG_R0,status);trace=[]
 def hook(uc,addr,size,_):
  trace.append(hex(addr))
  if addr==0x16250:uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x161bc|1,0x16252,count=30)
 row={'query_result':hex(status),'trace':trace,'exit':hex(u.reg_read(UC_ARM_REG_PC)),'legacy_source_reached':any(x in trace for x in ('0x1623a','0x16248','0x1624c'))};assert row['exit']=='0x16250' and not row['legacy_source_reached'];result['cases'].append(row)
a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
