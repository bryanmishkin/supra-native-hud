"""Compare actual emulator display captures with substituted source artwork."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);a=p.parse_args();out=a.experiment;scene=out/'scene'
def pixels(path):return np.asarray(Image.open(path).convert('RGB'))
def differences(a,b):
 m=np.any(a!=b,axis=2);y,x=np.where(m)
 return {'pixels':int(m.sum()),'bbox':[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None}
base=pixels(scene/'baseline-hud.png');cases=[]
for name,var in [('custom-a',0),('custom-b',1),('custom-a-return',0)]:
 actual=pixels(scene/f'{name}-hud.png');expected=pixels(out/f'expected-{var}.png');d=differences(base,actual);matches=[]
 # The corner marks define the exact source extent; search every valid origin.
 for order in [(0,1,2),(2,1,0)]:
  e=expected[:,:,order]
  for y in range(actual.shape[0]-132+1):
   for x in range(actual.shape[1]-408+1):
    if not np.array_equal(actual[y+1,x+1],e[1,1]):continue
    if not np.array_equal(actual[y+130,x+406],e[130,406]):continue
    if np.array_equal(actual[y:y+132,x:x+408],e):matches.append({'origin':[x,y],'channels':order,'exact_pixels':408*132})
 cases.append({'case':name,'variant':var,'change':d,'exact_source_matches':matches})
report=json.loads((scene/'combined-report.json').read_text())
manifest=json.loads((out/'asset-substitution.json').read_text())
checks={f:{'original_unchanged':hashlib.sha256((a.original/f).read_bytes()).hexdigest()==v['source'],'experiment_preserved':hashlib.sha256((out/'work/supra-mid'/f).read_bytes()).hexdigest()==v['experiment']} for f,v in manifest['files'].items()}
cleanup={d:differences(pixels(scene/f'baseline-{d}.png'),pixels(scene/f'final-cleared-{d}.png')) for d in ('hud','cluster')}
result={'cases':cases,'a_b_difference':differences(pixels(scene/'custom-a-hud.png'),pixels(scene/'custom-b-hud.png')),'a_return_difference':differences(pixels(scene/'custom-a-hud.png'),pixels(scene/'custom-a-return-hud.png')),'cleanup':cleanup,'image_hash_checks':checks,'acknowledgments':report['results'],'cleanup_ack':report['cleanup_ack'],'scope':'Modified offline NAND assets selected through the actual TestBmp scene. Discrete A/B selection, not arbitrary external delivery or streaming same-asset replacement.'}
result['passed']=all(c['exact_source_matches'] for c in cases) and not result['a_return_difference']['pixels'] and all(not c['pixels'] for c in cleanup.values()) and all(all(v.values()) for v in checks.values()) and report['cleanup_ack'] and not report['errors']
(out/'scene-analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if not result['passed']:raise SystemExit(2)
