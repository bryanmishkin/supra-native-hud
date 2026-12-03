#!/usr/bin/env python3
"""Build a deduplicated, verified private retention bundle; never delete sources.
Join .zip.NNN parts in index order before opening the ZIP. The index records each
part's size/MD5/SHA256 and the complete ZIP hash. Restore by archive member map.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
BOOT={'0000161b','00001976','000051d4','00004ce9'}
def hashes(p):
 sha=hashlib.sha256();md5=hashlib.md5()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024**2),b''):sha.update(b);md5.update(b)
 return sha.hexdigest(),md5.hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',action='append',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 members=[];blobs={};manifests=[]
 for path in a.manifest:
  d=json.loads(path.read_text());assert d['verified'];root=path.parent/'verified';manifests.append({'source':str(path.resolve()),'sha256':hashes(path)[0]})
  for r in d['selected']:
   m=re.search(r'/btld_(\w{8})\.',r['path'])
   if m and m[1] not in BOOT:continue # unrelated bootloaders were only a conservative local extraction
   src=root/r['path'];sha,md5=hashes(src);assert sha==r['sha256'] and src.stat().st_size==r['size'];blobs.setdefault(sha,src)
   members.append({'source_set':path.parent.name,'member':r['path'],'size':r['size'],'crc':r['crc'],'sha256':sha,'blob':'content/'+sha})
 archive=a.out/'receiver-retention.zip';coverage={'scope':'All available selected G30 High/Mid/RR and identified High-M inputs, all CAFD, S15A/S15C/RR21 family databases/descriptions and mapping metadata; not the entire PSdZData catalog','members':members,'manifests':manifests}
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
  for sha,src in blobs.items():z.write(src,'content/'+sha)
  z.writestr('coverage.json',json.dumps(coverage,indent=2))
  for i,path in enumerate(a.manifest):
   z.write(path,f'evidence/{i:02d}-manifest.json')
   listing=path.parent/'listing.txt'
   if listing.exists():z.write(listing,f'evidence/{i:02d}-archive-listing.txt')
 with zipfile.ZipFile(archive) as z:
  for sha in blobs:
   h=hashlib.sha256()
   with z.open('content/'+sha) as f:
    for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
   assert h.hexdigest()==sha,'Restore verification failed'
 print('Restored and verified unique payloads:',len(blobs),'mapped members:',len(members),flush=True)
 parts=[]
 with archive.open('rb') as f:
  i=1
  while True:
   b=f.read(70*1024**2)
   if not b:break
   part=a.out/f'receiver-retention.zip.{i:03d}';part.write_bytes(b);sha,md5=hashes(part);parts.append({'file':part.name,'size':len(b),'sha256':sha,'md5':md5});i+=1
 sha,md5=hashes(archive);index={'archive':archive.name,'size':archive.stat().st_size,'sha256':sha,'md5':md5,'unique_payloads':len(blobs),'mapped_members':len(members),'parts':parts,'restore':'Concatenate numbered parts in this index order into receiver-retention.zip; verify complete SHA256, then use coverage.json to restore original paths from content hashes.'};(a.out/'index.json').write_text(json.dumps(index,indent=2));(a.out/'coverage.json').write_text(json.dumps(coverage,indent=2));print(json.dumps({k:v for k,v in index.items() if k!='parts'}),flush=True);print('Upload parts:',len(parts),flush=True)
if __name__=='__main__':main()
