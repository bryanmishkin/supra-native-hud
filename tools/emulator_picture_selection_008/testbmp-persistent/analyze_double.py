"""Strict acceptance of repeated full-area updates plus owned-resource/display cleanup."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--frames',type=int,default=32);a=p.parse_args();s=a.experiment/'scene'
r=json.loads((s/'persistent-report.json').read_text());wire=json.loads((s/'combined-report.json').read_text())
def rgb(p):return np.asarray(Image.open(p).convert('RGB'))
rows=[]
for x in r.get('gpu_updates',[]):
 i=x['frame'];actual=rgb(s/f'gpu-update-{i}-hud.png')[54:186,36:444];source=rgb(s/f'gpu-expected-{i}.png')
 rows.append({'frame':i,'exact':bool(np.array_equal(actual,source)),'actual_sha256':hashlib.sha256(actual.tobytes()).hexdigest(),'source_sha256':hashlib.sha256(source.tobytes()).hexdigest()})
label='final-cleared' if (s/'final-cleared-hud.png').exists() else 'failure-cleared'
cleanup={d:int(np.any(rgb(s/f'baseline-{d}.png')!=rgb(s/f'{label}-{d}.png'),axis=2).sum()) for d in ('hud','cluster')}
m=json.loads(a.manifest.read_text());hashes={f:all(hashlib.sha256((base/f).read_bytes()).hexdigest()==v['source'] for base in (a.original,a.experiment/'work/supra-mid')) for f,v in m['files'].items()}
errors=[r[k] for k in ('error','cleanup_error') if k in r]+wire['errors']
result={'scope':'Controlled emulator runtime calls, not a stock external binding or car implementation. Two retained bitmap/wrapper buffers, with inactive GPU resource recreation before swap.','frame_count':len(rows),'exact_fullarea_frames':sum(x['exact'] for x in rows),'distinct_fullarea_frames':len({x['actual_sha256'] for x in rows}),'owned_resources_released':r.get('owned_resources_released',False),'cleanup_changed_pixels':cleanup,'image_hashes_unchanged':hashes,'diagnostic_operations':wire['results'],'errors':errors,'external_binding_proven':False,'all_hardware_frames_or_car_refresh_rate_proven':False,'frames':rows}
result['two_distinct_bitmap_buffers']=len(r.get('double_buffers',[]))==2 and all(len({x[k] for x in r['double_buffers']})==2 for k in ('h','p','wrapper'))
result['inactive_use_counts_verified']=len(r.get('buffer_states',[]))==a.frames and all(x['use_counts'][(x['frame']+1)%2]==1 for x in r['buffer_states'])
result['frame_order_verified']=[x['frame'] for x in rows]==list(range(a.frames))
result['accepted']=result['two_distinct_bitmap_buffers'] and result['inactive_use_counts_verified'] and result['frame_order_verified'] and len(rows)==a.frames and all(x['exact'] for x in rows) and len({x['actual_sha256'] for x in rows})==a.frames and result['owned_resources_released'] and not any(cleanup.values()) and all(hashes.values()) and not errors and [x['request'] for x in wire['results']]==['3102a102','3101a1025c000000','3102a102']
(a.experiment/'double-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='frames'},indent=2))
if not result['accepted']:raise SystemExit(2)
