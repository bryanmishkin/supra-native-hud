#!/usr/bin/env python3
"""Strict SWFL segment decoding and cross-platform evidence index, offline only.
Markers/hashes identify comparison candidates, not externally reachable services.
"""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
MARKERS=[b'__ghs_VFSClientConnection',b'TestBmp',b'MaskImage',b'Composite',b'AssetPackage',b'SDCardDev:a',b'ki_NaviPiP',b'Pos_3D_RightArea']
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--selection',type=Path,required=True);p.add_argument('--unpacker',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 manifest=json.loads((a.selection/'manifest.json').read_text());assert manifest['verified']
 spec=importlib.util.spec_from_file_location('stock_unpack',a.unpacker);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 a.out.mkdir(parents=True,exist_ok=False);results=[];decoded_total=0
 for row in manifest['selected']:
  if row['kind']!='bin':continue
  binary=a.selection/'verified'/row['path'];raw=binary.read_bytes();assert sha(raw)==row['sha256']
  xmlpath=row['path'].replace('.bin.','.xml.');xmlrow=next(r for r in manifest['selected'] if r['path']==xmlpath);xml=(a.selection/'verified'/xmlpath).read_bytes();assert sha(xml)==xmlrow['sha256']
  segs=module.segments(xml.decode('utf-8'));assert segs,'No flash segments';folder=a.out/(row['unit']+'-'+row['version']);folder.mkdir();spans=[]
  for i,s in enumerate(segs):
   assert 0<=s['src']<=s['src_end']<len(raw)
   size=s['dst_end']-s['dst']+1;assert 0<size<=512*1024**2
   decoded_total+=size;assert decoded_total<=4*1024**3,'Decoded output exceeds 4 GiB budget'
   assert not any(s['dst']<end and start<=s['dst_end'] for start,end in spans),'Overlapping target segments'
   spans.append((s['dst'],s['dst_end']+1));data=raw[s['src']:s['src_end']+1]
   if s['packed']:
    assert s['method']=='NRV',s['method'];data=module.nrv2b(data)
   assert len(data)==size,('Decoded segment length differs; no padding/truncation allowed',row['path'],i,len(data),size)
   f=folder/f'{i:03d}-{s["dst"]:08x}.bin';f.write_bytes(data)
   results.append({'unit':row['unit'],'version':row['version'],'segment':i,'address':hex(s['dst']),'size':size,'sha256':sha(data),'file':str(f.resolve()),'markers':{m.decode():[hex(x.start()) for x in re.finditer(re.escape(m),data)] for m in MARKERS}})
   (a.out/'segments-progress.json').write_text(json.dumps(results,indent=2))
 groups={}
 for r in results:groups.setdefault(r['sha256'],[]).append({k:r[k] for k in ('unit','version','segment','address')})
 report={'scope':__doc__,'archive_listing_sha256':manifest['listing_sha256'],'segments':results,'identical_segment_groups':[g for g in groups.values() if len(g)>1],'candidate_segments':[r['file'] for r in results if any(r['markers'].values())]}
 (a.out/'comparison.json').write_text(json.dumps(report,indent=2));print('Decoded',len(results),'strict segments; indexed marker candidates',len(report['candidate_segments']))
if __name__=='__main__':main()
