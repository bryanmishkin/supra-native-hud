from pathlib import Path
import json,hashlib
from PIL import Image,ImageChops
p=Path(__file__).resolve().parent;r=json.loads((p/'normal/sink-watch-video-report.json').read_text())
def diff(a,b):
 return sum(x!=(0,0,0) for x in ImageChops.difference(Image.open(a).convert('RGB'),Image.open(b).convert('RGB')).getdata())
before=json.loads((p/'firmware-before.json').read_text());after={n:hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in before}
o=dict(transactions=len(r['transactions']),cases=len(r['cases']),selections=sorted(set(str(c.get('selection',c.get('requested_selection'))) for c in r['cases'])),performance_frames=r['performance_frames'],cleanup_errors=r['cleanup_errors'],cleanup_pixels={d:diff(p/f'normal/baseline-{d}.png',p/f'normal/sink-watch-video-cleared-{d}.png') for d in ('hud','cluster')},all_binary_files_unchanged=before==after,changed_binary_paths=[n for n in before if before[n]!=after[n]],firmware_unchanged=all(before[n]==after[n] for n in before if Path(n).parent==Path('outputs/hud-full-emulator-008/supra-mid') and Path(n).name in ('5ffc.bin','5ffb.bin','5ffe.bin','5ffd.bin','nor.bin','full.bin','k_image.bin')))
(p/'analysis.json').write_text(json.dumps(o,indent=2));print(json.dumps(o))
