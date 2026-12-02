"""Verify actual complete scene crops, cleanup and immutable image identities."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args();s=a.experiment/'scene'
r=json.loads((s/'persistent-report.json').read_text());wire=json.loads((s/'combined-report.json').read_text())
def image(p):return np.asarray(Image.open(p).convert('RGB'))
def roi(p):return image(p)[54:186,36:444]
cleanup_label='final-cleared' if (s/'final-cleared-hud.png').exists() else 'failure-cleared'
clean={d:int(np.any(image(s/f'baseline-{d}.png')!=image(s/f'{cleanup_label}-{d}.png'),axis=2).sum()) for d in ('hud','cluster')}
manifest=json.loads(a.manifest.read_text());hashes={f:all(hashlib.sha256((base/f).read_bytes()).hexdigest()==v['source'] for base in (a.original,a.experiment/'work/supra-mid')) for f,v in manifest['files'].items()}
initial=bool(np.array_equal(roi(s/'bound-once-a-hud.png'),image(s/'expected-a.png')))
in_place=bool(np.array_equal(roi(s/'in-place-b-no-invalidation-hud.png'),image(s/'expected-b.png')))
checks=[]
for row in r.get('gpu_updates',[]):
 i=row['frame'];checks.append(bool(np.array_equal(roi(s/f'gpu-update-{i}-hud.png'),image(s/f'gpu-expected-{i}.png'))))
notifications=[bool(np.array_equal(roi(s/f'gpu-notify-{x["frame"]}-hud.png'),image(s/f'gpu-expected-{x["frame"]}.png'))) for x in r.get('property_notifications',[])]
identities={tuple(row[k] for k in ('bitmap','pixels','wrapper','texture')) for row in r.get('gpu_updates',[])}
result=dict(scope=r['scope'],initial_binding_exact=initial,in_place_without_invalidation_exact=in_place,native_gpu_frames=len(checks),native_gpu_exact_matches=sum(checks),notification_frames=len(notifications),notification_exact_matches=sum(notifications),actual_distinct_gpu_crops=len({hashlib.sha256(roi(s/f'gpu-update-{x["frame"]}-hud.png').tobytes()).hexdigest() for x in r.get('gpu_updates',[])}),persistent_native_identity_count=len(identities),native_return_values=[x['native_return'] for x in r.get('gpu_updates',[])],cleanup_changed_pixels=clean,image_hashes_unchanged=hashes,diagnostic_operations=wire['results'],external_binding_proven=False,flicker_free_or_double_buffering_proven=False,errors=[r[k] for k in ('error','cleanup_error') if k in r]+wire['errors'])
if 'dirty_lookup' in r:result['native_dirty_reloads_factory']=r['dirty_lookup']['equals_factory_bytes'] and all(x['factory_bytes'] for x in r['repeat_native_lookups'])
(a.experiment/'persistent-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
assert initial and not any(clean.values()) and all(hashes.values()) and not result['errors']
assert [x['request'] for x in wire['results']]==['3102a102','3101a1025c000000','3102a102']
# A negative GPU result remains a valid measurement, not a rendering pass.
