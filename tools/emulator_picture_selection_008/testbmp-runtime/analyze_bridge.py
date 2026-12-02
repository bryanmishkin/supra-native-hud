"""Validate the explicit emulator bridge without claiming a stock binding API."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args();scene=a.experiment/'scene'
r=json.loads((scene/'runtime-report.json').read_text());run=json.loads((scene/'combined-report.json').read_text());manifest=json.loads(a.manifest.read_text())
def rgb(p):return np.array(Image.open(p).convert('RGB'))
checks={f:all(hashlib.sha256((base/f).read_bytes()).hexdigest()==v['source'] for base in (a.original,a.experiment/'work/supra-mid')) for f,v in manifest['files'].items()}
frames=[]
for v in r['records']:
 if v['kind']!='bridged-frame':continue
 i=v['frame'];expected=Image.open(scene/f'expected-external-{i}.png').convert('RGBA');decoded=(scene/f'native-decoded-{i}.rgba').read_bytes()
 mapped=decoded if v['channel_order']=='RGBA' else Image.frombytes('RGBA',(408,132),decoded,'raw','BGRA').tobytes()
 frames.append({'frame':i,'native_decode_exact':mapped==expected.tobytes(),'actual_fullarea_exact':bool(np.array_equal(rgb(scene/f'bridged-external-{i}-hud.png')[54:186,36:444],np.array(expected.convert('RGB')))),'native_decoded_sha256':hashlib.sha256(decoded).hexdigest(),'host_bridge_required':True})
cleanup={d:int(np.any(rgb(scene/f'baseline-{d}.png')!=rgb(scene/f'final-cleared-{d}.png'),axis=2).sum()) for d in ('hud','cluster')}
result={'scope':r['scope'],'frames':frames,'unique_native_decoded_frames':len({x['native_decoded_sha256'] for x in frames}),'cleanup_changed_pixels':cleanup,'images_unchanged':checks,'runtime_error':r.get('error'),'cleanup_errors':[r[k] for k in ('debug_cleanup_error','resource_cleanup_error') if k in r],'run_errors':run['errors'],'external_stock_binding_proven':False,'continuous_flicker_free_stream_proven':False}
result['controlled_bridge_pass']=len(frames)==12 and result['unique_native_decoded_frames']==12 and all(x['native_decode_exact'] and x['actual_fullarea_exact'] for x in frames) and not any(cleanup.values()) and all(checks.values()) and not result['runtime_error'] and not result['cleanup_errors'] and not result['run_errors'] and run['cleanup_ack']
(a.experiment/'bridge-analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if not result['controlled_bridge_pass']:raise SystemExit(2)
