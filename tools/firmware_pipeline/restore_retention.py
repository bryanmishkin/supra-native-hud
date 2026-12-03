#!/usr/bin/env python3
"""Verify numbered retention parts, reconstruct ZIP and restore original paths.
Never deletes input parts. Destination must not already exist.
"""
import argparse,hashlib,json,shutil,tempfile,zipfile
from pathlib import Path,PurePosixPath
def safe(name):
 p=PurePosixPath(name)
 if p.is_absolute() or '..' in p.parts or '\\' in name:raise ValueError('Unsafe retained path')
 return Path(*p.parts)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();index=json.loads(a.index.read_text());a.out.mkdir(parents=True,exist_ok=False)
 with tempfile.TemporaryDirectory(prefix='retention-restore-',dir=a.out) as tmp:
  archive=Path(tmp)/'retention.zip';whole=hashlib.sha256();size=0
  with archive.open('wb') as dst:
   for r in index['parts']:
    part=a.index.parent/safe(r['file'])
    if not part.exists() and r.get('download_name'):part=a.index.parent/safe(r['download_name'])
    h=hashlib.sha256();n=0
    with part.open('rb') as src:
     for b in iter(lambda:src.read(4*1024**2),b''):dst.write(b);h.update(b);whole.update(b);n+=len(b);size+=len(b)
    assert n==r['size'] and h.hexdigest()==r['sha256'],'Part verification failed'
  assert size==index['size'] and whole.hexdigest()==index['sha256'],'ZIP verification failed'
  with zipfile.ZipFile(archive) as z:
   coverage=json.loads(z.read('coverage.json'));verified=set()
   for r in coverage['members']:
    if r['blob'] not in verified:
     h=hashlib.sha256();n=0
     with z.open(r['blob']) as src:
      for b in iter(lambda:src.read(4*1024**2),b''):h.update(b);n+=len(b)
     assert n==r['size'] and h.hexdigest()==r['sha256'],'Payload verification failed';verified.add(r['blob'])
    dst=a.out/safe(r['source_set'])/safe(r['member']);dst.parent.mkdir(parents=True,exist_ok=True)
    assert not dst.exists(),'Duplicate output path'
    with z.open(r['blob']) as src,dst.open('wb') as target:shutil.copyfileobj(src,target)
  print('Verified and restored',len(coverage['members']),'original archive paths')
if __name__=='__main__':main()
