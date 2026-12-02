"""Assess exact stock full-area replacement against externally uploaded pixels."""
import argparse,json,hashlib
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('experiment',type=Path);a=p.parse_args();s=a.experiment/'scene'
r=json.loads((s/'stock-swap-observations.json').read_text());c=json.loads((s/'combined-report.json').read_text());e=json.loads((s/'graphical-report.json').read_text())
def pixels(p):return Image.open(p).convert('RGB')
def same(a,b):return ImageChops.difference(a,b).getbbox() is None
source_hashes=set()
for f in s.glob('uploaded-*.png'):
 im=Image.open(f).convert('RGBA')
 source_hashes.update(hashlib.sha256(im.tobytes('raw',mode)).hexdigest() for mode in ('RGBA','BGRA'))
frames=[]
for i in range(8):
 f=s/f'rebind-{i:02d}-hud.png'
 if not f.exists():continue
 selector=(0x5c,0x5d)[i%2];control=s/('factory-00-hud.png' if selector==0x5c else 'factory-02-hud.png')
 frame=pixels(f).crop((36,54,444,186));factory=pixels(control).crop((36,54,444,186));custom=pixels(s/f'uploaded-{i:02d}.png')
 events=[x for x in r['events'] if x['phase']==f'upload-{i:02d}']
 settled=next(s.glob(f'graphical-v2-{i:02d}-*-hud.png'),None)
 frames.append(dict(settled_matches_factory=same(pixels(settled).crop((36,54,444,186)),factory) if settled else None,index=i,order='selector-before-reference' if i<4 else 'reference-before-selector',matches_factory_crop=same(frame,factory),matches_custom_crop=same(frame,custom),native_binds=[x for x in events if x['kind']=='bind']))
binds=[x for x in r['events'] if x['kind']=='bind'];end='final-cleared' if (s/'final-cleared-hud.png').exists() else 'failure-cleared'
result=dict(scope='Original paired receiver, external full-size Guidance uploads plus stock TestBmp replacement in two publication orders. Read-only debugger observation; no binding injection.',frames=frames,uploads_completed=len(e['cases']),upload_sizes=[[x['width'],x['height']] for x in e['cases']],custom_native_bind_counts={k:sum(x['consumer']==k and x.get('pixel_sha256') in source_hashes for x in binds) for k in ('TestBmp','guidance')},native_bind_counts={k:sum(x['consumer']==k for x in binds) for k in ('TestBmp','guidance')},providers=[x for x in r['events'] if x['kind']=='factory_provider'],all_binds_inactive=all(x['gpu']=='0x0' for x in binds),cleanup={d:same(pixels(s/f'baseline-{d}.png'),pixels(s/f'{end}-{d}.png')) for d in ('hud','cluster')},errors=r['observer_errors']+c['errors']+e['cleanup_errors'])
result['external_full_area_custom_proven']=len(frames)==8 and all(x['matches_custom_crop'] for x in frames) and result['custom_native_bind_counts']['TestBmp']>0 and not result['errors'] and all(result['cleanup'].values())
result['all_settled_frames_factory']=len(frames)==8 and all(x['settled_matches_factory'] for x in frames)
(s/'assessment.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('frames','providers')},indent=2))
