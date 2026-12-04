"""Verify actual worker timing, flash isolation and full-display cleanup."""
import argparse,json,hashlib,statistics
from pathlib import Path
from PIL import Image
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--gear-unverified',action='store_true');a=p.parse_args();out=a.output;n=out/'normal';r=json.loads((n/'graphical-report.json').read_text());result={'worker_sha256':r['worker_sha256'],'modes':{},'cleanup':{}}
assert not r['cleanup_errors']
for display in ('hud','cluster'):
 base=np.asarray(Image.open(n/f'graphical-baseline-{display}.png'))
 for mode in ('steady','flash',''):
  name=(mode+'-' if mode else '')+'cleared'
  after=np.asarray(Image.open(n/f'graphical-{name}-{display}.png'))
  count=int(np.any(base!=after,axis=2).sum());result['cleanup'][name+'-'+display]=count;assert count==0
for mode in ('steady','flash'):
 rows=[json.loads(l) for l in (n/(mode+'.jsonl')).read_text().splitlines()]
 if r.get('combined'):
  boost=[row for row in rows if row.get('v2_frame') and row.get('boost_visible')]
  assert boost and all(abs(row['boost_psi']-14.503774)<.00001 for row in boost)
  gear=[row for row in rows if row.get('factory_gear')]
  assert gear and all(row['raw']==7 for row in gear)
  if a.gear_unverified:assert all(row['raw_valid'] and not row['mapped'] and not row['mapping_validated'] for row in gear)
  else:assert all(row['mapped'] for row in gear)
 if r.get('sport'):
  performance=[row for row in rows if row.get('factory_sport')]
  assert performance
  good=[v for v in performance if v['power_valid'] and v['torque_valid']]
  assert good and all(v['power']==403.2 and v['torque']==320 for v in good)
  if r.get('expire_sport'):
   assert not performance[-1]['power_valid'] and not performance[-1]['torque_valid']
   assert any(not v['power_valid'] and not v['torque_valid'] for v in performance)
  else:assert len(good)==len(performance)
 samples=[row['sample_ms'] for row in rows if 'sample_ms' in row]
 gaps=[b-a for a,b in zip(samples,samples[1:])];assert gaps and min(gaps)>=100 and max(gaps)<=200,gaps
 images=[]
 for f in sorted(n.glob(f'graphical-{mode}-[0-9]*-hud.png')):
  # Compare steady-state content, excluding entry/exit animations. Cleanup is checked above.
  if not (15 if r.get('expire_sport') else 10)<=int(f.name.split('-')[-2])<=35:continue
  img=np.asarray(Image.open(f));base=np.asarray(Image.open(n/'graphical-baseline-hud.png'))
  if np.any(img!=base):images.append(img)
 assert images
 unique={hashlib.sha256(i.tobytes()).hexdigest():i for i in images}
 result['modes'][mode]=dict(samples=len(samples),median_sample_gap_ms=statistics.median(gaps),max_sample_gap_ms=max(gaps),distinct_visible_frames=len(unique))
 if mode=='steady':
  assert len(unique)==1;steady=images[0]
  if r.get('expire_sport'):
   transitions=[]
   for f in sorted(n.glob('graphical-steady-[0-9]*-hud.png')):
    prior=np.asarray(Image.open(f));mask=np.any(prior!=steady,axis=2);ys,xs=np.where(mask)
    if len(xs) and xs.min()>=338 and xs.max()<419 and ys.min()>=74 and ys.max()<89:
     transitions.append(dict(frame=f.name,pixels=int(mask.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]))
   assert transitions,'No isolated valid-to-expired performance transition captured'
   result['performance_expiry_transitions']=transitions
 else:
  assert len(unique)==2
  diffs=[]
  for img in unique.values():
   mask=np.any(img!=steady,axis=2);ys,xs=np.where(mask)
   if len(xs):
    box=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)];assert box in ([409,55,436,63],[401,56,415,63], [422,56,436,63]),box;diffs.append(dict(pixels=int(mask.sum()),bbox=box))
  assert len(diffs)==1;result['flash_difference']=diffs[0]
before=json.loads((out/'firmware-before.json').read_text());runtime=Path(json.loads((out/'emulator-location.json').read_text())['work'])/'supra-mid' if (out/'emulator-location.json').exists() else Path('outputs/hud-full-emulator-008/supra-mid')
assert len(before)==7;result['firmware_unchanged']=all(hashlib.sha256((runtime/f).read_bytes()).hexdigest()==h for f,h in before.items());assert result['firmware_unchanged']
result['transactions']=len(r['transactions']);assert all(t['return_code']==0 for t in r['transactions'])
(out/'worker-analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
