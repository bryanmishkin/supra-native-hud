#!/usr/bin/env python3
"""Verify exact native call sites linking named composite cache to scene loader."""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
m=Cs(CS_ARCH_ARM,CS_MODE_ARM);calls={0x2e9ecc:0x2f9dd8,0x2f9f64:0x2ede70,0x2ede88:0x30f4c4,0x30f4cc:0x31cfe4,0x31d09c:0x32ed3c,0x31d1f8:0x32f4ac,0x30d8c8:0x31cfe4,0x30d8dc:0x31d100};rows=[]
for site,target in calls.items():
 i=next(m.disasm(b[site-0x10000:site-0x10000+4],site));assert i.mnemonic in ('b','bl') and int(i.op_str[1:],0)==target
 rows.append({'site':hex(site),'target':hex(target),'instruction':i.mnemonic+' '+i.op_str})
assert struct.unpack_from('<I',b,0xabf738-0x10000)[0]==0x2e9ec8
segments={}
for start,end in [(0x32ec54,0x32ecbc),(0x32ed3c,0x32ed58),(0x32f4ac,0x32f4c8),(0x2e9ec0,0x2e9ed0),(0x32ee80,0x32eea0),(0x31d1ec,0x31d200)]:segments[hex(start)]=[f'{i.address:x} {i.mnemonic} {i.op_str}' for i in m.disasm(b[start-0x10000:end-0x10000],start)]
r={'passed':True,'sha256':sha,'calls':rows,'provider_table':{'base':'0xabf634','slot':'0x104','stored_pointer_at':'0xabf738','target':'0x2e9ec8','context_adjustment':'0x388'},'correction':'Prior scan32ecb4 is a resource-helper interior;32f4bc is an interior BL in composite apply. Correct composite create32ed3c/apply32f4ac entries have native callers. Earlier empty caller scan cannot support an absence conclusion.','segments':segments,'scope':'Static exact-instruction/pointer assertions plus separately saved36 native type-dispatch executions. This connects existing named provider ownership to serialized scene creation; it does not establish external admission or remote service handler.'}
a.out.write_text(json.dumps(r,indent=2)+'\n');print('PASS: 8 call sites, provider slot+0x104, corrected function-entry evidence')
