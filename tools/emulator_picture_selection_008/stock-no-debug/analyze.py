"""Verify pixels and cleanup independently of transport acknowledgements."""
import argparse,json,statistics,hashlib
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('experiment',type=Path);a=p.parse_args();s=a.experiment/'scene'
def img(n):return Image.open(s/n).convert('RGB')
def eq(a,b):return a.size==b.size and ImageChops.difference(a,b).getbbox() is None
r=json.loads((s/'external-sequence.json').read_text());g=json.loads((s/'graphical-report.json').read_text());c=json.loads((s/'combined-report.json').read_text());launch=json.loads((a.experiment/'qemu-launch-proof.json').read_text());refs={};factory=[]
for row in r['factory_cases']:
 im=img(f"factory-{row['index']:02d}-hud.png");refs.setdefault(row['selector'],im);factory.append(eq(im,refs[row['selector']]))
proof=[]
for path in sorted(s.glob('graphical-v2-*-hud.png')):
 index=int(path.name.split('-')[2]);source=g['cases'][index]['source_index'];expected=Image.frombytes('RGBA',(230,36),(s/f'perf-{source:03d}.bgra').read_bytes(),'raw','BGRA').convert('RGB');actual=img(path.name)
 proof.append({'index':index,'source':source,'exact':eq(actual.crop((207,55,437,91)),expected),'display_sha256':hashlib.sha256(actual.tobytes()).hexdigest()})
latencies=sorted(x['update_ms'] for x in g['cases']);cleanup={d:eq(img('baseline-'+d+'.png'),img('final-cleared-'+d+'.png')) for d in ('hud','cluster')}
result={'factory_frames':len(factory),'factory_frames_exact':all(factory),'factory_variants_differ':len(refs)==2 and not eq(*refs.values()),'custom_updates':len(g['cases']),'captured_custom_frames':proof,'custom_captures_exact':len(proof)==18 and all(x['exact'] for x in proof),'distinct_custom_sources':len({x['pixel_sha256'] for x in g['cases']}),'update_transaction_ms':{'median':statistics.median(latencies),'p95':latencies[int(.95*(len(latencies)-1))],'max':max(latencies)},'display_cleanup_exact':cleanup,'errors':g['cleanup_errors']+c['errors'],'no_debugger_launch':len(launch)==2 and all(' -gdb ' not in x['command'] and ' -S ' not in x['command'] for x in launch),'scope':'Factory 408x132 and custom 230x36 are separate tests. Transaction latency excludes sampling waits and is not end-to-end displayed refresh latency. No full-area custom binding proof.','full_area_custom_binding_proven':False}
(s/'assessment.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='captured_custom_frames'},indent=2))
assert result['factory_frames']==12 and result['factory_frames_exact'] and result['factory_variants_differ']
assert result['custom_updates']==255 and result['custom_captures_exact'] and all(cleanup.values()) and not result['errors'] and result['no_debugger_launch']
