from pathlib import Path
import json,hashlib
from PIL import Image,ImageChops
p=Path(__file__).resolve().parent
results=[]
def pixels(a,b):
 a=Image.open(a).convert('RGB');b=Image.open(b).convert('RGB')
 d=ImageChops.difference(a,b)
 return sum(px!=(0,0,0) for px in d.getdata())
for d in sorted([p/x for x in ('passive','list-icon','passive-list-icon') if (p/x).exists()]):
 report=d/'stage-picture-report.json'
 if not report.exists():continue
 r=json.loads(report.read_text());groups={}
 for f in d.glob('*maneuver-*-hud.png'):
  h=hashlib.sha256(Image.open(f).convert('RGB').tobytes()).hexdigest()
  groups.setdefault(h,[]).append(f.name)
 results.append(dict(model=d.name,transactions=len(r['transactions']),cases=r['cases'],cleanup_errors=r['cleanup_errors'],hud_groups=list(groups.values()),cleanup_pixels={display:pixels(d/f'stage-picture-baseline-{display}.png',d/f'stage-picture-final-cleared-{display}.png') for display in ('hud','cluster')}))
before=json.loads((p/'firmware-before.json').read_text());w=Path('outputs/hud-full-emulator-008/supra-mid')
after={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in before}
out=dict(models=results,firmware_unchanged=before==after,firmware_after=after)
(p/'analysis.json').write_text(json.dumps(out,indent=2))
print(json.dumps(dict(models=[dict(model=x['model'],transactions=x['transactions'],matrix_cases=sum('maneuver_type' in c for c in x['cases']),unique_hud_frames=len(x['hud_groups']),cleanup_pixels=x['cleanup_pixels'],errors=x['cleanup_errors']) for x in results],firmware_unchanged=out['firmware_unchanged'])))
