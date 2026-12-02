#!/usr/bin/env python3
"""Read-only corpus inventory. Presence/index hits are not execution coverage."""
import argparse, collections, hashlib, json, os, re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
root=a.root.resolve(); out=a.out.resolve(); out.mkdir(parents=True,exist_ok=True)
prune={'.git','node_modules','__pycache__','analysis-venv','rea-runtime','qemu-11.1.3','.venv','site-packages','ziglang','build-x86'}
patterns={
 'receiver_firmware':r'decoded008|receiver-match|hud-external-command|firmware|swfl_|btld_|norboot',
 'headunit_filesystems':r'headunit|head-unit|rea-firmware|boot1|ifs|filesystem|car-session.*(?:library|mount|runtime)',
 'emulator':r'emulator|hmiemu|bimmulator',
 'captures':r'\.pcap(?:ng)?$|packet|capture|recording',
 'coding':r'cafd|coding|ncd|svt|swe|psdz',
 'prior_research':r'\.(?:md|json|txt)$',
 'archives':r'\.(?:zip|7z|tar|tgz|zst|gz|xz)$',
 'gold_master':r'gold.master|v1-baseline',
}
terms={
 'vfs':re.compile(r'__ghs_VFSClientConnection|VFSClient|VFS server'),
 'named_registration':re.compile(r'named.{0,30}(?:asset|resource|package)|package.{0,20}registr',re.I),
 'package_notifications':re.compile(r'package.{0,30}notif|2eb3f4|2ec4f4',re.I),
 'serialized_composite':re.compile(r'serialized.{0,30}composite|composite.{0,30}serial|32f3bc|32f880',re.I),
 'maskimage':re.compile(r'MaskImage|CdaMaskImage'),
 'consumer_replacement':re.compile(r'consumer.{0,30}(?:replac|reconstruct|swap)|inactive.{0,20}(?:buffer|wrapper)',re.I),
}
files=[];hits=[]; errors=[]
for top in ['outputs','work']:
 for d,ds,fs in os.walk(root/top,followlinks=False):
  ds[:]=sorted(x for x in ds if x not in prune and not (Path(d)/x).is_symlink() and (Path(d)/x).resolve()!=out)
  for n in sorted(fs):
   f=Path(d)/n
   if f.is_symlink():continue
   rel=str(f.relative_to(root)); cats=[k for k,v in patterns.items() if re.search(v,rel,re.I)]
   if not cats:continue
   try:
    st=f.stat();row={'path':rel,'bytes':st.st_size,'categories':cats};files.append(row)
    if f.suffix.lower() in {'.md','.json','.txt'} and st.st_size<=2_000_000:
     b=f.read_bytes();s=b.decode('utf8',errors='replace')
     found={k: [{'line':s.count('\n',0,m.start())+1,'match':m.group(0)} for m in list(v.finditer(s))[:8]] for k,v in terms.items() if v.search(s)}
     if found:hits.append({'path':rel,'sha256':hashlib.sha256(b).hexdigest(),'terms':found})
   except OSError as e:errors.append({'path':rel,'error':str(e)})
summary={'scope':'outputs and work; pruned development dependencies and emulator source/build vendor trees; no symlink traversal. Indexing is not semantic inspection or native execution.', 'file_count':len(files),'categories':{k:{'files':sum(k in f['categories'] for f in files),'bytes':sum(f['bytes'] for f in files if k in f['categories'])} for k in patterns},'term_hit_documents':len(hits),'errors':errors}
(out/'file-inventory.json').write_text(json.dumps(files,indent=2)+'\n');(out/'evidence-term-index.json').write_text(json.dumps(hits,indent=2)+'\n');(out/'inventory-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
