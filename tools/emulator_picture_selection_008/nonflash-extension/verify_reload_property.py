"""Execute native pending-reload ownership property with empty dependency list.
Synthetic local owner and entry; NOT external admission or pixel update proof.
"""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
n=Native(b);key=0xd38dbc;owner=0x3009000;entry=0x300a000
# Exact lazy-initializer property layout seen at 2e536c..2e538c.
n.words(key,1,0,0,0x484bb4);n.words(owner,0);n.words(entry,0,0,0,0)
n.call(0x2e4ce4,entry,owner);n.call(0x121420,owner,key)
from unicorn.arm_const import UC_ARM_REG_R0
slot=n.u.reg_read(UC_ARM_REG_R0);assert n.word(slot)==entry
n.call(0x2e4da4,entry,owner);n.call(0x121420,owner,key);assert n.word(n.u.reg_read(UC_ARM_REG_R0))==0
r={'passed':True,'image_sha256':SHA,'attach':'0x2e4ce4','detach':'0x2e4da4','read':'0x121420','key':hex(key),'observed_attached_entry':hex(entry),'observed_detached_value':0,'scope':'Actual native property attach/read/remove, synthetic local owner and entry with empty dependency list. Key initialized using exact lazy-initializer layout. No external admission, nonempty dependency notifications, provider replacement, rendering or continuous updates established.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
