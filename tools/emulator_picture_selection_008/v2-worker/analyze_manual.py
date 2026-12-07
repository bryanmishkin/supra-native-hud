"""Correlate decoded gear -> actual worker upload -> complete native HUD pixels."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from ric_rle32 import decode_bgra
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();out=a.directory;n=out/'normal';result={'geometry':[230,36],'destination':[207,55],'modes':{},'cleanup':{}}
report=json.loads((n/'graphical-report.json').read_text());assert report['manual_gear'] and not report['cleanup_errors'];result['worker_sha256']=report['worker_sha256']
for mode in ('steady','flash'):
 rows=[json.loads(l) for l in (n/(mode+'.jsonl')).read_text().splitlines()];current=None;setting=None;labels=[]
 for r in rows:
  if r.get('shift_setting'):setting=r
  if r.get('manual_gear'):current=dict(r,shift_setting=setting)
  if r.get('method')==3:assert current is not None;labels.append(current)
 packets=[f for f in sorted(n.glob(mode+'-worker-request-*.bin')) if f.read_bytes()[2:4]==b'\0\3'];assert len(packets)==len(labels)
 images={}
 for f,label in zip(packets,labels):
  raw=decode_bgra(f.read_bytes()[46:],230*36);rgba=np.frombuffer(raw,dtype=np.uint8).reshape(36,230,4)
  # Native channel-swap encoding: decoder's first3 channels are displayed RGB.
  images.setdefault(rgba[:,:,:3].tobytes(),[]).append(dict(packet=f.name,**label))
 matched=[]
 for f in sorted(n.glob('graphical-'+mode+'-[0-9]*-hud.png')):
  displayed=np.array(Image.open(f).convert('RGB'))[55:91,207:437]
  candidates=images.get(displayed.tobytes(),[])
  if candidates:matched.append(dict(screenshot=f.name,sources=candidates))
 gears={s['gear'] for m in matched for s in m['sources'] if s['valid']};assert gears=={-1,0,1,2,3,4,5,6},(mode,gears)
 stamps=[r['sample_ms'] for r in rows if 'rpm' in r];gaps=[b-a for a,b in zip(stamps,stamps[1:])];assert max(gaps)<=200
 if report.get('v22_settings'):
  settings=[s['shift_setting'] for m in matched for s in m['sources']]
  assert {s['threshold_rpm'] for s in settings}=={6500,6600,7000}
  assert {s['enabled'] for s in settings}=={True,False}
  assert any(s['enabled'] and s['active'] for s in settings) and any(s['enabled'] and not s['active'] for s in settings)
 result['modes'][mode]=dict(rendered_gears=sorted(gears),exact_full_frame_matches=matched,max_rpm_gap_ms=max(gaps),uploads=len(packets))
for display in ('hud','cluster'):
 base=np.array(Image.open(n/f'graphical-baseline-{display}.png'))
 for name in ('steady-cleared','flash-cleared','cleared'):
  after=np.array(Image.open(n/f'graphical-{name}-{display}.png'));diff=int(np.any(base!=after,axis=2).sum());assert diff==0;result['cleanup'][name+'-'+display]=diff
runtime=Path(json.loads((out/'emulator-location.json').read_text())['work'])/'supra-mid';before=json.loads((out/'firmware-before.json').read_text());assert len(before)==7
result['receiver_inputs_unchanged']=all(hashlib.sha256((runtime/f).read_bytes()).hexdigest()==sha for f,sha in before.items());assert result['receiver_inputs_unchanged']
(out/'manual-gear-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'rendered_gears':sorted(gears),'modes':list(result['modes']),'complete_display_cleanup':result['cleanup'],'receiver_inputs_unchanged':True}))
