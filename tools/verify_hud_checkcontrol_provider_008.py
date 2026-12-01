"""Offline exact008 check-control bitmap lookup. Does not send vehicle requests.

Generated descriptor details may contain vendor data; keep output private.
"""
from pathlib import Path
import sys,hashlib,json,struct,argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--image',required=True,type=Path)
parser.add_argument('--output',required=True,type=Path)
args=parser.parse_args()
from verify_hud_asset_package_008 import Native,SHA
code=args.image.read_bytes()
assert hashlib.sha256(code).hexdigest()==SHA
n=Native(code);rows=[];out=0x3001000
for mid in range(3000):
 n.words(out,0,0);n.words(0x31fe000,out+4)
 ptr=n.call(0x2df09f,mid,0,0x81,out)[0]
 if not ptr:continue
 raw=bytes(n.u.mem_read(ptr,12));width,height,fmt,reserved,data=struct.unpack('<HHHHI',raw)
 assert 0x10000 <= ptr < 0x10000+len(code)-12
 assert 0x10000 <= data < 0x10000+len(code)
 assert (width,height)==(64,64) and fmt in (16,32)
 rows.append({'message':mid,'descriptor':hex(ptr),'width':width,'height':height,'format':fmt,'reserved':reserved,'data':hex(data),'offsets':[struct.unpack('<H',n.u.mem_read(out+delta,2))[0] for delta in (0,4)]})
unique={r['descriptor']:r for r in rows}
report={'code_sha256':SHA,'scope':'Native stock check-control provider lookup, message IDs 0..2999, item0, locale0x81; no external requests or rendered output','provider':'0x2df09e','cases':len(rows),'unique_descriptors':len(unique),'sizes':sorted(set((r['width'],r['height'],r['format']) for r in rows)),'rows':rows}
args.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
