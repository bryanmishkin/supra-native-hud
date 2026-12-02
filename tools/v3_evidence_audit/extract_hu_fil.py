"""Extract a specified plain FIL member from an already local HU package copy."""
import argparse,hashlib,json,mmap,struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--name',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
with a.package.open('rb') as f:
 b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);needle=('Name='+a.name+';Tag=FIL;CPU=Omap;').encode();at=b.find(needle)
 if at<0:raise SystemExit('Requested FIL member not found')
 h=at+len(needle);n=struct.unpack_from('<I',b,h+3)[0]
 if b[h]!=4 or h+9+n>len(b):raise SystemExit('Unrecognized or incomplete FIL record')
 data=b[h+9:h+9+n];a.out.write_bytes(data)
 print(json.dumps({'name':a.name,'record':hex(at),'length':n,'sha256':hashlib.sha256(data).hexdigest()}))
