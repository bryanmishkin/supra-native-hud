#!/usr/bin/env python3
"""Compare host heap walker with unchanged008 native diagnostic on saved RAM.

Only the diagnostic log sink is intercepted. No live emulator/car access.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC,UC_ARM_REG_LR,UC_ARM_REG_SP
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
from heap_stats import heap_stats,snapshot_reader
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--image',type=Path,required=True);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
ram=a.snapshot.read_bytes();n=Native(code)
for addr,size in ((0xf60000,0x2900000-0xf60000),(0x2a00000,0x600000),(0x5000000,0x1000000)):n.u.mem_map(addr,size)
n.u.mem_write(0xc60000,ram)
logs=[]
def observe(u,address,size,data):
 if address==0x2de392:
  words=struct.unpack('<10I',u.mem_read(u.reg_read(UC_ARM_REG_SP),40))
  assert words[1]==0x19366c
  logs.append(dict(high_water_bytes=words[3],managed_bytes=words[5],in_use_bytes=words[7],fragmentation_reported=words[9]))
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
n.u.hook_add(UC_HOOK_CODE,observe);n.call(0x193551)
assert len(logs)==1 and not n.intercepts
host=heap_stats(snapshot_reader(ram,0xc60000))
assert all(host[k]==logs[0][k] for k in ('managed_bytes','in_use_bytes'))
r=dict(passed=True,image_sha256=SHA,snapshot_sha256=hashlib.sha256(ram).hexdigest(),native=logs[0],host=host,native_intercepts=['logging only'],limits='Native diagnostic and host chunk walk agree on one saved normally booted emulator snapshot. This is validation of metric extraction, not a new autonomous run or proof of allocation stability over time.')
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
