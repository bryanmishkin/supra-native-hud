from pathlib import Path
import json,hashlib,shutil
from PIL import Image,ImageChops
p=Path(__file__).resolve().parent;w=Path('outputs/hud-full-emulator-008/supra-mid')
def diff(a,b):
 im=ImageChops.difference(Image.open(a).convert('RGB'),Image.open(b).convert('RGB'))
 return dict(pixels=sum(v!=(0,0,0) for v in im.getdata()),bbox=im.getbbox())
r=json.loads((p/'combined-report.json').read_text())
before=json.loads((p/'firmware-before.json').read_text());after={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in before}
comparisons={name:{d:diff(p/f'baseline-{d}.png',p/f'{name}-{d}.png') for d in ('hud','cluster')} for name in ('short','extended','rgb-cleared','short-cleared','extended-cleared','grid-cleared','final-cleared')}
for name in ('link.in','link.out'):shutil.copyfile(w/'run'/name,p/name)
result=dict(transactions=len(r['results']),replies=r['results'],comparisons=comparisons,firmware_unchanged=before==after,cleanup_errors=r['errors'],cleanup_ack=r['cleanup_ack'],exits=json.loads((p/'combined-exit.json').read_text()),scope='008 external A102 parameter admission. Valid RGB/grid are factory controls, not custom HUD proof. Extra bytes are deliberately bounded to four; no arbitrary selector sweep or memory writes.')
(p/'analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
assert result['firmware_unchanged'] and result['cleanup_ack'] and not result['cleanup_errors']
assert all(x['pixels']==0 for rows in comparisons.values() for x in rows.values())
