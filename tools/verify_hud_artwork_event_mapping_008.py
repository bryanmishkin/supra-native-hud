#!/usr/bin/env python3
from pathlib import Path
import sys,hashlib,struct,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_hud_asset_package_008 import Native,SHA
parser=argparse.ArgumentParser(description='Offline native event lookup; no external writes')
parser.add_argument('--image',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
code=args.image.read_bytes()
assert hashlib.sha256(code).hexdigest()==SHA
n=Native(code)
table=n.word(0x3fdc8c)
rows=[struct.unpack('<II',n.u.mem_read(table+i*8,8)) for i in range(244)]
results=[]
for source in sorted(set(r[1] for r in rows)):
 n.words(0x3001000,0xffffffff)
 accepted,_=n.call(0x3fdc67,source,0x3001000)
 expected=next(r[0] for r in rows if r[1]==source)
 assert accepted==1 and n.word(0x3001000)==expected
 results.append({'source':hex(source),'hmi':hex(expected)})
unknown=[]
for source in [0xffffffff,0x10000,0x10001]:
 assert source not in [r[1] for r in rows]
 n.words(0x3001000,0x11223344)
 accepted,_=n.call(0x3fdc67,source,0x3001000)
 assert accepted==0 and n.word(0x3001000)==0x11223344
 unknown.append(source)
targets={hex(x):[r for r in results if r['hmi']==hex(x)] for x in [0x1ee,0x12a,0x12b,0x12c,0x12d,0x12e]}
report={'passed':True,'code_sha256':SHA,'table':hex(table),'entries':len(rows),'unique_sources':len(results),'mapped_targets':targets,'negative_controls':unknown,'limits':'Native lookup only. Fixed table read without mutation; no network requests, callback execution or rendering. Does not prove that a different publisher or external route cannot exist.'}
args.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='mapping'},indent=2))
