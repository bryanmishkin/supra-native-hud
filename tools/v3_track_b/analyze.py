"""Compare actual paired output, individual controls, and full-display cleanup."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
root=Path(sys.argv[1]);scene=root/'scene'
def im(p):return np.array(Image.open(p).convert('RGB'))
def diff(a,b):
 m=np.any(a!=b,axis=2);ys,xs=np.where(m)
 return {'pixels':int(m.sum()),'bounds':None if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]}
b=im(scene/'baseline-hud.png');g=im(scene/'guidance-alone-hud.png')
r={'guidance':diff(g,b),'comparisons':[],'cleanup':{},'source_hashes_unchanged':True}
for p in sorted((scene/'simultaneous').glob('popup-v2-*-hud.png')):
 q=scene/'popup-alone'/p.name;r['comparisons'].append({'frame':p.name,'simultaneous_vs_popup_alone':diff(im(p),im(q)),'simultaneous_vs_baseline':diff(im(p),b),'popup_alone_vs_baseline':diff(im(q),b)})
assert len(r['comparisons'])==2, 'both held Popup frames are required'
expected=np.array(Image.frombytes('RGBA',(230,36),(scene/'perf-000.bgra').read_bytes(),'raw','BGRA').convert('RGB'))
r['guidance_pixels_exact']=bool(np.array_equal(g[55:91,207:437],expected));assert r['guidance_pixels_exact']
r['guidance_after_popup']=diff(im(scene/'simultaneous-withdrawn-hud.png'),g)
for d in ['hud','cluster']:
 r['cleanup'][d]=diff(im(scene/f'baseline-{d}.png'),im(scene/f'final-cleared-{d}.png'));assert r['cleanup'][d]['pixels']==0
originals=json.loads((root/'originals.json').read_text());assert len(originals)==8
for item in originals:
 p=root/'work/supra-mid'/item['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
for p in [scene/'graphical-report.json',scene/'simultaneous/popup-report.json',scene/'popup-alone/popup-report.json']:
 assert json.loads(p.read_text())['cleanup_errors']==[]
assert json.loads((scene/'external-sequence.json').read_text())['guidance_exit']==0
assert r['guidance_after_popup']['pixels']==0
assert all(x['simultaneous_vs_popup_alone']['pixels']==0 for x in r['comparisons'])
launches=json.loads((root/'qemu-launch-proof.json').read_text());assert len(launches)==2 and all(' -gdb ' not in x['command'] and ' -S ' not in x['command'] for x in launches)
r['no_debugger_launch']=True
(root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
