#!/usr/bin/env python3
"""Enumerate stored exact008 consumer/provider operation pointers, not wire reachability."""
import argparse,hashlib,json,struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
ops={0x32ed3c:'composite_load_entry',0x32f4ac:'composite_apply_entry',0x30d8c0:'scene_factory_wrapper',0x30f4c4:'node_resource_wrapper',0x31cfe4:'typed_scene_create',0x31d100:'typed_scene_apply',0x308e28:'alias_dispatch',0x308d50:'alias_registration',0x1ca4d6:'mask_image_adapter',0x2eb3f4:'package_notification',0x2ec4f4:'package_observer',0x2e111c:'package_registration_facade',0x2e5bf8:'package_registration',0x2e9de4:'named_bitmap_lookup'}
rows=[]
for addr,name in ops.items():
 for ptr in [addr,addr|1]:
  for off in range(0,len(b)-3,4):
   if struct.unpack_from('<I',b,off)[0]!=ptr:continue
   ctx=[]
   for c in range(max(0,off-16),min(len(b)-3,off+20),4):ctx.append({'address':hex(c+0x10000),'value':hex(struct.unpack_from('<I',b,c)[0])})
   rows.append({'operation':name,'target':hex(addr),'stored':hex(ptr),'site':hex(off+0x10000),'context':ctx,'table_membership_verified':False})
r={'sha256':sha,'scope':'All 4-byte-aligned words in exact main component. Stored pointers alone do not prove executable tables, callers, externally writable properties, or admission. No direct-call tests are repeated.','rows':rows}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({n:[x['site'] for x in rows if x['operation']==n] for n in ops.values()},indent=2))
