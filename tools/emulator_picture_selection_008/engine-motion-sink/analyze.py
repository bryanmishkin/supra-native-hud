from pathlib import Path
import json,hashlib,shutil
from PIL import Image,ImageChops
p=Path(__file__).resolve().parent;d=p/'normal';r=json.loads((d/'sink-watch-video-report.json').read_text())
def diff(a,b):
 a=Image.open(a).convert('RGB');b=Image.open(b).convert('RGB');im=ImageChops.difference(a,b)
 return dict(pixels=sum(v!=(0,0,0) for v in im.getdata()),bbox=im.getbbox())
before=json.loads((p/'firmware-before.json').read_text());w=Path('outputs/hud-full-emulator-008/supra-mid');after={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in before}
for name in ('link.in','link.out'):
 shutil.copyfile(w/'run'/name,p/name)
o=dict(transactions=len(r['transactions']),cases=len(r['cases']),selections=sorted(set(tuple(c['selection']) for c in r['cases'])),performance_frames=r['performance_frames'],cleanup_errors=r['cleanup_errors'],firmware_unchanged=before==after,cleanup={display:diff(d/f'baseline-{display}.png',d/f'sink-watch-video-cleared-{display}.png') for display in ('hud','cluster')},exits=json.loads((p/'combined-exit.json').read_text()),full_area_proven=False)
(p/'analysis.json').write_text(json.dumps(o,indent=2));print(json.dumps(o))
assert not o['cleanup_errors'] and o['firmware_unchanged'] and all(x['pixels']==0 for x in o['cleanup'].values())
