#!/usr/bin/env python3
"""Compare verified graphics units and unpatched NORboot sections across families.
Static byte/marker comparison only; no inferred external service accessibility.
"""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
MARKERS=[b'__ghs_VFSClientConnection',b'TestBmp',b'MaskImage',b'AssetPackage',b'Composite',b'SDCardDev:a',b'ki_NaviPiP',b'Pos_3D_RightArea']
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--comparison',type=Path,required=True);p.add_argument('--norboot-tool',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 src=json.loads(a.comparison.read_text());groups={}
 for r in src['segments']:
  if r['unit'] in ['00003314','00003318','000051d7']:groups.setdefault((r['unit'],r['version']),[]).append(r)
 a.out.mkdir(parents=True,exist_ok=False);report=[]
 for (unit,version),rows in sorted(groups.items()):
  folder=a.out/(unit+'-'+version);folder.mkdir();base=min(int(r['address'],16) for r in rows);top=max(int(r['address'],16)+r['size'] for r in rows)
  assert 0<top-base<=64*1024**2,'unexpected graphics address span'
  flat=bytearray(b'\xff')*(top-base)
  for r in rows:
   b=Path(r['file']).read_bytes();assert digest(b)==r['sha256'] and len(b)==r['size'];off=int(r['address'],16)-base;flat[off:off+len(b)]=b
  image=folder/'graphics.bin';image.write_bytes(flat);magic=flat.find(b'NORboot\0');entry={'unit':unit,'version':version,'base':hex(base),'flat_sha256':digest(flat),'norboot_offset':magic,'sections':[]}
  if magic>=0:
   with (folder/'norboot.log').open('w') as log:subprocess.run([sys.executable,str(a.norboot_tool.resolve()),str(image.resolve()),str((folder/'boot').resolve())],check=True,stdout=log,stderr=subprocess.STDOUT)
   for f in sorted((folder/'boot').glob('*.bin')):
    b=f.read_bytes();entry['sections'].append({'address':f.stem,'size':len(b),'sha256':digest(b),'markers':{m.decode():[hex(x.start()) for x in re.finditer(re.escape(m),b)] for m in MARKERS}})
  else:entry['note']='No NORboot container; separate family layout, not missing-service evidence'
  report.append(entry);(a.out/'progress.json').write_text(json.dumps(report,indent=2))
 equal={}
 for r in report:
  for s in r['sections']:equal.setdefault(s['sha256'],[]).append({'unit':r['unit'],'version':r['version'],'address':s['address']})
 result={'scope':__doc__,'graphics':report,'identical_sections':[v for v in equal.values() if len(v)>1]}
 (a.out/'boot-comparison.json').write_text(json.dumps(result,indent=2));print('Graphics variants:',len(report),'unpatched boot sections:',sum(len(r['sections']) for r in report))
if __name__=='__main__':main()
