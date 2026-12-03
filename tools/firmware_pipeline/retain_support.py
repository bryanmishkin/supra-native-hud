#!/usr/bin/env python3
"""Retain supporting programming metadata for G30/RR research before archive removal.
No vehicle operations. All BTLD/CAFD versions retained conservatively; no SWFL/SWFK
payloads here (receiver SWFL pairs are separately verified). No full extraction.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path,PurePosixPath
from selective import verify
FAMILIES={'S15A','S15C','RR21'}
def select(text,boot_only=False,sibling_only=False):
 rows=[];seen=set()
 for block in text.split('\n\n'):
  d=dict(s.split(' = ',1) for s in block.splitlines() if ' = ' in s);p=d.get('Path','');size=int(d.get('Size',0));parts=PurePosixPath(p).parts
  wanted=p.startswith(('psdzdata/swe/btld/','psdzdata/swe/cafd/','psdzdata/mapping/')) or (len(parts)>2 and parts[1] in ('kiswb','mainseries') and parts[2] in FAMILIES) or p in ('psdzdata/extLibs/kis.jar','psdzdata/extLibs/codesyslib.jar')
  boot=p.startswith(tuple('psdzdata/swe/'+kind+'/'+kind+'_'+unit+'.' for kind,unit in [('btld','0000161b'),('btld','00001976'),('btld','000051d4'),('flsl','00001975'),('flsl','00001af3'),('flsl','000051d5')]))
  if sibling_only:wanted=p.startswith(tuple('psdzdata/swe/'+kind+'/'+kind+'_'+unit+'.' for kind,unit in [('btld','00004ce9'),('flsl','00004cea')]+[('swfl',f'{n:08x}') for n in range(0x4ceb,0x4cef)]))
  elif boot_only:wanted=boot
  else:wanted=wanted or boot
  if not wanted or not size:continue
  assert not PurePosixPath(p).is_absolute() and '..' not in parts and '\\' not in p and p not in seen
  seen.add(p);assert len(d.get('CRC',''))==8
  rows.append({'path':p,'size':size,'crc':d['CRC'].upper()})
 assert rows and sum(r['size'] for r in rows)<12*1024**3
 return rows
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--listing',type=Path,required=True);p.add_argument('--sevenzip',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--boot-only',action='store_true');p.add_argument('--sibling-only',action='store_true');a=p.parse_args()
 a.out.mkdir(parents=True,exist_ok=False);before=a.archive.stat();rows=select(a.listing.read_text(),a.boot_only,a.sibling_only);(a.out/'plan.json').write_text(json.dumps(rows,indent=2));members=a.out/'members.txt';members.write_text(''.join(r['path']+'\n' for r in rows));staging=a.out/'extracting';staging.mkdir();print('Support selection:',len(rows),'files;',sum(r['size'] for r in rows),'bytes',flush=True)
 with (a.out/'extraction.log').open('w') as log:r=subprocess.run([str(a.sevenzip.resolve()),'x','-y','-spd','-bb0','-o'+str(staging.resolve()),str(a.archive.resolve()),'@'+str(members.resolve())],stdout=log,stderr=subprocess.STDOUT)
 assert r.returncode==0,'Extraction failed; no verified manifest'
 result=verify(staging,rows);after=a.archive.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),'Input changed'
 staging.rename(a.out/'verified');(a.out/'manifest.json').write_text(json.dumps({'verified':True,'archive':str(a.archive.resolve()),'listing_sha256':hashlib.sha256(a.listing.read_bytes()).hexdigest(),'selected':result},indent=2));print('Verified support files:',len(result),flush=True)
