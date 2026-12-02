"""Inventory retained archive coverage and compare named-resource markers without modifying inputs."""
import argparse, hashlib, json, re, struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();root=a.root
listing=root/'outputs/hud-full-archive-2026-11-30/archive-list.txt'
entries=[]
for block in listing.read_text().split('\n\n'):
 d=dict(re.findall(r'^([^=\n]+?) = (.*)$',block,re.M))
 if d.get('Path','').startswith('psdzdata/'):
  q=root/'outputs/hud-full-archive-2026-11-30/extracted'/d['Path']
  entries.append({'path':d['Path'],'size':int(d.get('Size',0)),'extracted':q.is_file()})
markers=[b'__ghs_VFSClientConnection',b'TestBmp',b'MaskImage',b'Composite',b'File System Client',b'SDCardDev:a',b'AssetPackage',b'Package',b'Candera']
sets={'004':root/'outputs/receiver-package-inspection-2026-11-20/receiver-004-verified/runtime','008':root/'outputs/hud-external-command-2026-11-30/decoded008'}
files=[]
for version,folder in sets.items():
 for f in sorted(folder.glob('*.bin')):
  b=f.read_bytes(); hits={m.decode():[hex(x.start()) for x in re.finditer(re.escape(m),b)] for m in markers}
  files.append({'version':version,'path':str(f.relative_to(root)),'size':len(b),'sha256':hashlib.sha256(b).hexdigest(),'markers':hits})
comparisons=[]
for name in ['5ffc-49800000.bin','5ffc-49490000.bin','5ffc-40800000.bin']:
 b0=(sets['004']/name).read_bytes();b1=(sets['008']/name).read_bytes()
 comparisons.append({'name':name,'identical':b0==b1,'bytes004':len(b0),'bytes008':len(b1),'same_offset_equal_bytes':sum(x==y for x,y in zip(b0,b1))})
r={'scope':'Raw exact marker matches are not provider registration or external accessibility evidence. Archive coverage compares listing entries against retained extraction only, not all workspace duplicates.','archive':{'listing_sha256':hashlib.sha256(listing.read_bytes()).hexdigest(),'entry_count':len(entries),'extracted_count':sum(x['extracted'] for x in entries),'bin_count':sum('.bin.' in x['path'] for x in entries),'bin_extracted_count':sum('.bin.' in x['path'] and x['extracted'] for x in entries),'related_bmw_3313_to_331b':[x for x in entries if re.search('swfl_0000331[3-9ab]\\.',x['path'])],'entries':entries},'component_scan':files,'comparison':comparisons}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'entry_count':len(entries),'extracted_count':sum(x['extracted'] for x in entries),'scanned_components':len(files),'comparison':comparisons},indent=2))
