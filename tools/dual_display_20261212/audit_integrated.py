#!/usr/bin/env python3
"""Pixel/cadence/ownership checks of saved actual receiver runs, no network."""
import argparse,hashlib,json,statistics
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('output',type=Path);a=p.parse_args();assert not a.output.exists()
def rgb(p):return np.asarray(Image.open(p).convert('RGB'))
base={d:rgb(a.evidence/'lifecycle-04'/('00-baseline-'+d+'.png')) for d in ('hud','cluster')}
refs={k:rgb(a.evidence/'worker-receiver-09'/(k+'-09s-cluster.png'))[132:155,960:1160] for k in ('performance','health','custom')}
result={'scope':'Saved native receiver pixels. Static title correspondence is not every numeric pixel or per-frame photon latency. Host pacing/RSS/CPU are not QNX performance.','runs':[]}
for run in sorted(a.evidence.glob('worker-receiver-*')):
 if not (run/'results.json').exists():continue
 r={'name':run.name,'screenshots':[],'cases':json.loads((run/'results.json').read_text())['cases']}
 for path in sorted(run.glob('*.png')):
  panel='hud' if path.stem.endswith('hud') else 'cluster';im=rgb(path);mask=np.any(im!=base[panel],axis=2)
  if panel=='hud':mask[55:91,207:437]=False
  else:mask[87:123,937:1167]=False;mask[125:345,829:1243]=False;mask[256:307,817:1260]=False
  row={'file':str(path.relative_to(a.evidence)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'changed_factory_pixels':int(mask.sum())}
  if panel=='cluster' and 'final' not in path.name:
   title=im[132:155,960:1160];row['matching_title']=[k for k,v in refs.items() if np.array_equal(v,title)]
  r['screenshots'].append(row)
 for case in r['cases']:
  path=run/case['name']/'forwarded-screen-posts.json'
  if path.exists():
   posts=json.loads(path.read_text());g=sorted((b['monotonic_ns']-a['monotonic_ns'])/1e6 for a,b in zip(posts,posts[1:]))
   if g:case['host_forward_gaps_ms']={'median':statistics.median(g),'p95':g[int(len(g)*.95)],'max':max(g)}
  resources=case.pop('resources',[])
  if resources:
   case['host_resources']={'rss_peak_kib':max(x['rss_kib'] for x in resources),'rss_at_10s_kib':next((x['rss_kib'] for x in resources if x['second']==10),None),'rss_end_kib':resources[-1]['rss_kib'],'cpu_percent_peak':max(x['cpu_percent'] for x in resources)}
 result['runs'].append(r)
result['all_factory_pixels_preserved']=all(x['changed_factory_pixels']==0 for r in result['runs'] for x in r['screenshots'])
a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'runs':len(result['runs']),'all_factory_pixels_preserved':result['all_factory_pixels_preserved']}))
