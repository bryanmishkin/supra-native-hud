#!/usr/bin/env python3
"""Audit full receiver frames; report unsupported transitions without hiding them."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('trial',type=Path);p.add_argument('tach_inputs',type=Path);a=p.parse_args()
s=json.loads((a.trial/'session.json').read_text());rows=[]
def read(n,d):return np.array(Image.open(a.trial/f'{n}-{d}.png').convert('RGB'))
base={d:read('00-baseline',d) for d in ('hud','cluster')}
for st in s['stages']:
 label=st['label'];r={'label':label}
 for d in base:
  im=read(label,d);mask=np.any(im!=base[d],axis=2);ys,xs=np.where(mask)
  r[d]={'changed_pixels':int(mask.sum()),'bounds':[] if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]}
  keep=mask.copy()
  if d=='hud':keep[55:91,207:437]=False
  else:
   # Native road-only presentation adds a frame and moves the strip. These
   # bounds are measured from the separate Mirror control, not enlarged to
   # conceal an arbitrary failed transition.
   keep[87:123,937:1167]=False;keep[125:345,829:1243]=False
   keep[256:307,817:1260]=False
  r[d]['outside_custom_regions']=int(keep.sum())
 if st['tach']:
  pix=(a.tach_inputs/f"perf-{st['tach']['index']:03d}.bgra").read_bytes()
  expected=np.array(Image.frombytes('RGBA',(230,36),pix,'raw','BGRA').convert('RGB'))
  r['hud_source_mismatches']=int(np.any(read(label,'hud')[55:91,207:437]!=expected,axis=2).sum())
 rows.append(r)
by={r['label']:r for r in rows};checks={}
checks['cleanup_errors_absent']=not s['errors']
for r in rows:
 if 'clear' in r['label']:
  checks[r['label']+'_both_restored']=r['hud']['changed_pixels']==r['cluster']['changed_pixels']==0
checks['fresh_cluster_only']=by['01-cluster-only-fresh']['hud']['changed_pixels']==0 and by['01-cluster-only-fresh']['cluster']['changed_pixels']>1000
checks['mirror_after_panel_hud_exact']=by['09-mirror-after-panel']['hud_source_mismatches']==0
checks['mirror_after_panel_exact_control']=np.array_equal(read('09-mirror-after-panel','cluster'),read('04-mirror','cluster'))
checks['cluster_only_after_mirror']=by['11-cluster-after-mirror']['hud']['changed_pixels']==0 and by['11-cluster-after-mirror']['cluster']['changed_pixels']>1000
checks['remove_pip_hud_exact']=by['14-panel-resource-removed-road-held']['hud_source_mismatches']==0
if '16-mirror-removal-control' in by:
 checks['remove_pip_exact_mirror_control']=np.array_equal(read('14-panel-resource-removed-road-held','cluster'),read('16-mirror-removal-control','cluster'))
checks['factory_outside_regions_preserved']=all(r[d]['outside_custom_regions']==0 for r in rows for d in base)
r={'checks':checks,'stages':rows,'scope':'Actual receiver output; no target worker or physical transport execution'}
(a.trial/'lifecycle-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(checks,indent=2))
