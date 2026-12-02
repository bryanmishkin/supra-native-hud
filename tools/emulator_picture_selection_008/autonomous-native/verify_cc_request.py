"""Exact008 CcHUD request setter/getter and native visibility-store fragment.

State/table/node objects are isolated fixture allocations. No full scene or
external warning delivery is claimed by this test.
"""
import argparse,json,sys
from pathlib import Path
from unicorn.arm_const import *
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
n=Native(a.image.read_bytes());n.u.mem_map(0x2000000,0x800000)
base=0x2053ebc;slot=base+4*12;node=0x3008000
n.words(slot,0,node);n.words(slot+8,0);n.words(node+8,0x42)
rows=[]
for label,entry,wanted in [('show',0x1a6a7f,1),('hide',0x1a6a77,0),('show_again',0x1a6a7f,1)]:
 n.call(entry);request=n.call(0x1a5c01,4)[0];actual_node=n.call(0x1a5bf5,4)[0]
 assert request==wanted and actual_node==node
 # Execute original visibility-consumer instructions, using its actual stack
 # argument layout and index register. Stop before the following diagnostic log.
 n.u.reg_write(UC_ARM_REG_R6,4);n.u.reg_write(UC_ARM_REG_SP,0x31fe000);n.words(0x31fe024,node)
 n.u.emu_start(0x1a4dc1,0x1a4dd2,count=100)
 visible=bytes(n.u.mem_read(node+0x36,1))[0]
 assert visible==wanted
 rows.append(dict(action=label,entry=hex(entry),requested=request,node=hex(actual_node),visible=visible))
report=dict(scope=__doc__,receiver_sha256=SHA,slot=4,request_table=hex(base),request_byte=hex(slot+8),node_pointer_slot=hex(slot+4),consumer_fragment=['0x1a4dc0','0x1a4dd2'],results=rows)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
