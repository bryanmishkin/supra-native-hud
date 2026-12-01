from pathlib import Path
import json,hashlib
from PIL import Image,ImageChops
p=Path(__file__).resolve().parent;d=p/'normal';r=json.loads((d/'popup-report.json').read_text())
def diff(a,b):
 return sum(x!=(0,0,0) for x in ImageChops.difference(Image.open(a).convert('RGB'),Image.open(b).convert('RGB')).getdata())
w=Path('outputs/hud-full-emulator-008/supra-mid');before=json.loads((p/'firmware-before.json').read_text());after={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in before}
previous=Path('outputs/hud-radio-tune-complete-2026-12-01/normal')
o=dict(transactions=len(r['transactions']),cases=r['cases'],cleanup_errors=r['cleanup_errors'],firmware_unchanged=before==after,cleanup_pixels={display:diff(d/f'popup-baseline-{display}.png',d/f'popup-cleared-{display}.png') for display in ('hud','cluster')},prior_run_pixel_differences={f.name:diff(f,previous/f.name) for f in d.glob('popup-*-hud.png') if (previous/f.name).exists()},capability_response_identical=(d/'popup-wire-01-response.bin').read_bytes()[16:]==(previous/'popup-wire-01-response.bin').read_bytes()[16:])
(p/'analysis.json').write_text(json.dumps(o,indent=2));print(json.dumps(o))
