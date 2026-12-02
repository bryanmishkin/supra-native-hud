#!/usr/bin/env python3
"""Inventory a decompressed QNX image and verify a private emulator archive."""
import argparse, hashlib, json, re, struct, zipfile
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--storage',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 b=a.boot.read_bytes();h=b.index(bytes.fromhex('eb7eff00'));start=h+struct.unpack_from('<I',b,h+0x20)[0];size=struct.unpack_from('<I',b,h+0x2c)[0];fs=b[start:start+size];pos=struct.unpack_from('<I',fs,16)[0];rows=[]
 needles=[b'__ghs_VFSClientConnection',b'MaskImage',b'TestBmp',b'Composite',b'ResourceManager',b'qnet',b'/mnt/share',b'io-pkt',b'devb-',b'mount']
 while pos+24<=len(fs):
  n,ext,inode,mode,gid,uid,mtime=struct.unpack_from('<HHLLLLL',fs,pos)
  if not n: break
  assert n>=24 and pos+n<=len(fs)
  if mode & 0xf000 == 0x8000:
   off,length=struct.unpack_from('<II',fs,pos+24);name=fs[pos+32:pos+n].split(b'\0')[0].decode();data=fs[off:off+length];assert len(data)==length
   matches={k.decode():[m.start() for m in re.finditer(re.escape(k),data)] for k in needles if k in data}
   rows.append(dict(name=name,offset=off,bytes=length,sha256=sha(data),matches=matches))
   if 'script' in name.lower() or name.endswith('.sh'): (a.out/('boot-'+Path(name).name+'.raw')).write_bytes(data)
  pos+=n
 (a.out/'boot-files.json').write_text(json.dumps(dict(source=str(a.boot),sha256=sha(b),files=rows),indent=2))
 with zipfile.ZipFile(a.storage) as z:
  manifest=json.loads(z.read('MANIFEST.json')); verified=[]
  for row in manifest['files']:
   data=z.read(row['name']);digest=sha(data);assert digest==row['sha256'] and len(data)==row['size']; verified.append(dict(name=row['name'],size=len(data),sha256=digest))
 (a.out/'private-storage-verification.json').write_text(json.dumps(dict(archive=str(a.storage),manifest=manifest,verified=verified),indent=2))
 print(json.dumps(dict(boot_files=len(rows),boot_matches=[r for r in rows if r['matches']],archive_files_verified=len(verified)),indent=2))
if __name__=='__main__': main()
