"""Targeted extraction from the retained expanded boot image; no downloads."""
import argparse,hashlib,json,struct
from pathlib import Path
BOOT='1a173f988000a07e59c3789307f6a9688614afb4a4a6d766cf60c4b7d6f96c38'
PLUGIN='cfd6d589854ed7e2787d170fe33c16584a4a52d947d998704fcb3af3c9f8e488'
def extract(boot,manifest,out):
 b=boot.read_bytes();assert hashlib.sha256(b).hexdigest()==BOOT
 m=json.loads(manifest.read_text());r=next(x for x in m['files'] if x['name']=='boot/lib/libnbt_starter_plugin-omap.so')
 h=b.index(bytes.fromhex('eb7eff00'));fs=h+struct.unpack_from('<I',b,h+0x20)[0]
 # Manifest offsets are filesystem-relative, NOT absolute image offsets.
 d=b[fs+r['offset']:fs+r['offset']+r['bytes']]
 assert len(d)==r['bytes'] and hashlib.sha256(d).hexdigest()==PLUGIN==r['sha256']
 with out.open('xb') as f:f.write(d)
 return dict(boot_sha256=BOOT,plugin_sha256=PLUGIN,filesystem_base=fs,absolute_offset=fs+r['offset'],bytes=len(d))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('boot',type=Path);p.add_argument('manifest',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(extract(a.boot,a.manifest,a.out)))
