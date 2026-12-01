"""Measure actual emulator output and verify resource-cleanup evidence, offline only."""
from pathlib import Path
import json,hashlib,statistics
import numpy as np
from PIL import Image
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();p=a.output;n=p/'normal'
reports=list(n.glob('*-report.json'))
assert len(reports)==1, reports
report=reports[0];prefix=report.name.removesuffix('-report.json');r=json.loads(report.read_text())
out=dict(transactions=len(r['transactions']),cases=r['cases'],cleanup_errors=r['cleanup_errors'],cleanup_pixels={},changed_from_baseline={})
times=sorted(c['update_ms'] for c in r['cases'][1:] if 'update_ms' in c)
if times:out['update_ms']=dict(median=statistics.median(times),p95=times[int(.95*(len(times)-1))],maximum=max(times))
for display in ['hud','cluster']:
 base=np.asarray(Image.open(n/f'{prefix}-baseline-{display}.png').convert('RGB'))
 end=np.asarray(Image.open(n/f'{prefix}-cleared-{display}.png').convert('RGB'))
 out['cleanup_pixels'][display]=int(np.any(base!=end,axis=2).sum())
 for f in n.glob(f'*-{display}.png'):
  a=np.asarray(Image.open(f).convert('RGB'));mask=np.any(a!=base,axis=2);ys,xs=np.where(mask)
  out['changed_from_baseline'][f.name]=dict(pixels=int(mask.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1] if len(xs) else None)
before=json.loads((p/'firmware-before.json').read_text());w=Path('outputs/hud-full-emulator-008/supra-mid')
out['firmware_unchanged']=all(hashlib.sha256((w/f).read_bytes()).hexdigest()==v for f,v in before.items())
(p/'analysis.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k not in ['cases','changed_from_baseline']}))
assert not out['cleanup_errors'] and not any(out['cleanup_pixels'].values()) and out['firmware_unchanged'], 'Cleanup or image-integrity check failed'
