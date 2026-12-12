#!/usr/bin/env python3
"""Measure saved receiver RGB frames and retain claim boundaries."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('trial',type=Path);p.add_argument('tach_inputs',type=Path);a=p.parse_args();s=json.loads((a.trial/'session.json').read_text())
def im(label,d):return np.asarray(Image.open(a.trial/(label+'-'+d+'.png')).convert('RGB'))
base={d:im('00-baseline',d) for d in ('hud','cluster')};results=[];previous=None
for row in s['stages']:
 label=row['label'];r=dict(label=label,elapsed_seconds=row['seconds'])
 for d in base:
  x=im(label,d);mask=np.any(x!=base[d],axis=2);yy,xx=np.where(mask);keep=mask.copy()
  if d=='hud':keep[55:91,207:437]=False
  else:
   keep[87:123,937:1167]=False;keep[125:345,829:1243]=False;keep[256:307,817:1260]=False
  r[d+'_outside_custom_regions']=int(keep.sum())
  r[d+'_changed_pixels']=int(mask.sum());r[d+'_bounds']=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)] if len(xx) else []
 if row['tach'] and not ('clear' in label or 'withdrawn' in label):
  source=np.asarray(Image.frombytes('RGBA',(230,36),(a.tach_inputs/('perf-%03d.bgra'%row['tach']['index'])).read_bytes(),'raw','BGRA').convert('RGB'))
  r['hud_matches_source']=bool(np.array_equal(im(label,'hud')[55:91,207:437],source))
 if label.startswith('dashboard-') and label[len('dashboard-'):].isdigit():
  panel=im(label,'cluster')[125:345,829:1243];r['panel_sha256']=hashlib.sha256(panel.tobytes()).hexdigest();r['source_rgba_sha256']=row['video']
  if previous:r['source_changed']=row['video']!=previous['source_rgba_sha256'];r['panel_changed']=r['panel_sha256']!=previous['panel_sha256']
  previous=r
 results.append(r)
checks=dict(factory_regions_preserved=all(r[d+'_outside_custom_regions']==0 for r in results for d in base),cleanup_errors_absent=not s['errors'],both_displays_restored=all(np.array_equal(base[d],im('99-final-clear',d)) for d in base),hud_source_matches=all(r.get('hud_matches_source',True) for r in results),panel_changes_correspond_to_source=all(r.get('source_changed')==r.get('panel_changed') for r in results if 'source_changed' in r))
frames=s['video_frames'];t=[r['seconds'] for r in frames];deltas=np.diff(t);r=dict(checks=checks,stages=results,transmitted_video_frames=len(frames),transmit_gap_ms=dict(median=float(np.median(deltas)*1000),p95=float(np.percentile(deltas,95)*1000),maximum=float(max(deltas)*1000)) if len(deltas) else {},scope='Host send spacing and sampled native receiver screenshots; not acquisition-to-photon latency or physical QNX Screen timing.')
(a.trial/'audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='stages'},indent=2))
