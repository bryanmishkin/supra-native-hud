#!/usr/bin/env python3
"""List and extract only related receiver SWFL payload/XML pairs. Never full-extract.
A valid directory is not download completion: selected CRCs must pass. Solid
archives may require decoding unselected compressed data without writing it.
"""
import argparse,hashlib,json,os,re,subprocess,sys,tempfile,zlib
from pathlib import Path,PurePosixPath
TARGETS={f'0000331{x:x}' for x in range(3,12)}|{f'000051d{x:x}' for x in range(6,10)}
NAME=re.compile(r'^swfl_([0-9a-f]{8})\.(bin|xml|bsw)\.(\d{3}_\d{3}_\d{3})$',re.I)
def parse_listing(text):
 rows=[];seen=set()
 for block in text.split('\n\n'):
  d=dict(line.split(' = ',1) for line in block.splitlines() if ' = ' in line)
  if 'Path' not in d:continue
  path=d['Path'];m=NAME.fullmatch(PurePosixPath(path).name)
  if not m or m[1].lower() not in TARGETS:continue
  if PurePosixPath(path).is_absolute() or '..' in PurePosixPath(path).parts or '\\' in path or '\n' in path or path.startswith('-'):raise ValueError('Unsafe selected archive path')
  if path in seen:raise ValueError('Duplicate selected path')
  seen.add(path)
  rows.append(dict(path=path,unit=m[1].lower(),kind=m[2].lower(),version=m[3],size=int(d.get('Size',0)),crc=d.get('CRC','').upper(),block=d.get('Block')))
 return rows
def plan(rows):
 selected=[r for r in rows if r['kind'] in ('bin','xml') and r['size']>0]
 pairs={}
 for r in selected:pairs.setdefault((r['unit'],r['version']),set()).add(r['kind'])
 if any(kinds!={'bin','xml'} for kinds in pairs.values()):raise ValueError('Incomplete binary/XML pair')
 if any(not re.fullmatch('[0-9A-F]{8}',r['crc']) for r in selected):raise ValueError('Missing selected CRC')
 if sum(r['size'] for r in selected)>2*1024**3:raise ValueError('Selected payload exceeds 2 GiB budget')
 return selected
def verify(root,rows):
 expected={r['path'] for r in rows};actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
 if actual!=expected:raise ValueError('Extracted member set differs from selection')
 results=[]
 for r in rows:
  p=root/r['path']
  if p.is_symlink():raise ValueError('Symlink member')
  h=hashlib.sha256();crc=0;size=0
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1024**2),b''):h.update(b);crc=zlib.crc32(b,crc);size+=len(b)
  if size!=r['size'] or f'{crc:08X}'!=r['crc']:raise ValueError('CRC/size mismatch: '+r['path'])
  results.append(dict(r,sha256=h.hexdigest()))
 return results
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--sevenzip',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--extract',action='store_true');a=p.parse_args()
 a.out.mkdir(parents=True,exist_ok=True);archive=a.archive.resolve();before=archive.stat()
 with (a.out/'listing.txt').open('w') as stdout,(a.out/'listing.stderr').open('w') as stderr:
  r=subprocess.run([str(a.sevenzip.resolve()),'l','-slt','-ba',str(archive)],stdout=stdout,stderr=stderr)
 if r.returncode:raise RuntimeError('Archive listing failed; input may be incomplete. No extraction attempted.')
 listing=(a.out/'listing.txt').read_text();rows=parse_listing(listing);selected=plan(rows)
 result={'archive':str(archive),'archive_size':before.st_size,'archive_mtime_ns':before.st_mtime_ns,'listing_sha256':hashlib.sha256(listing.encode()).hexdigest(),'scope':'Selected member integrity only, not whole-archive verification','candidates':rows,'selected':selected,'selected_bytes':sum(r['size'] for r in selected),'verified':False}
 (a.out/'plan.json').write_text(json.dumps(result,indent=2));print(json.dumps({'members':len(selected),'bytes':result['selected_bytes'],'units':sorted({r['unit'] for r in selected})}),flush=True)
 if not a.extract or not selected:return
 final=a.out/'verified';staging=a.out/'extracting'
 if final.exists() or staging.exists():raise ValueError('Use a new output directory; prior results are never overwritten')
 staging.mkdir();members=a.out/'members.txt';members.write_text(''.join(r['path']+'\n' for r in selected))
 with (a.out/'extraction.log').open('w') as log:
  r=subprocess.run([str(a.sevenzip.resolve()),'x','-y','-spd','-bb0','-o'+str(staging.resolve()),str(archive),'@'+str(members.resolve())],stdout=log,stderr=subprocess.STDOUT)
 if r.returncode:raise RuntimeError('Selected extraction failed; partial files retained under extracting, never marked verified')
 verified=verify(staging,selected);after=archive.stat()
 if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError('Archive changed during extraction; leave unverified and retry after download completes')
 staging.rename(final);result.update(verified=True,selected=verified)
 (a.out/'manifest.json').write_text(json.dumps(result,indent=2));print('Verified selected payloads:',len(verified),flush=True)
if __name__=='__main__':main()
