"""Verify the generated external-enum table, not all receiver ingress paths."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
address=struct.unpack_from('<I',b,0x3fdc8c-0x10000)[0]
pairs=[struct.unpack_from('<II',b,address-0x10000+i*8) for i in range(244)]
n=Native(b);expected={}
for internal,external in pairs:expected.setdefault(external,internal)
rows=[]
for external,internal in expected.items():
 n.words(0x3009000,0xffffffff);assert n.call(0x3fdc67,external,0x3009000)[0]==1
 actual=n.word(0x3009000);assert actual==internal;rows.append({'external':hex(external),'internal':hex(actual)})
targets={0x12a,0x12b,0x12c,0x12d};matches=[r for r in rows if int(r['internal'],16) in targets]
r={'image_sha256':SHA,'table':hex(address),'table_records':len(pairs),'native_cases':len(rows),'asset_list_event_matches':matches,'mapping':rows,'scope':'Actual generated enum converter executed for every distinct advertised table input. None maps to asset list sources/names/count/kinds. No external packets sent. This excludes only this converter as a direct publisher-ID mapping, not other services, computed writers or transport paths.'}
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='mapping'}))
