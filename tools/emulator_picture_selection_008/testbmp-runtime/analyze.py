"""Report stock delivery separately from injected runtime changes and cleanup."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);a=p.parse_args();scene=a.experiment/'scene'
def rgb(p):return np.array(Image.open(p).convert('RGB'))
def diff(a,b):return int(np.any(a!=b,axis=2).sum())
r=json.loads((scene/'runtime-report.json').read_text());run=json.loads((scene/'combined-report.json').read_text());m=json.loads((a.experiment/'asset-substitution.json').read_text())
checks={k:hashlib.sha256((a.original/k).read_bytes()).hexdigest()==v['source'] and hashlib.sha256((a.experiment/'work/supra-mid'/k).read_bytes()).hexdigest()==v['experiment'] for k,v in m['files'].items()}
cleanup={d:diff(rgb(scene/f'baseline-{d}.png'),rgb(scene/f'final-cleared-{d}.png')) for d in ('hud','cluster')}
result={'stock_buffer_observations':[v for v in r['records'] if v['kind']=='stock-buffer'],'scene_observations':[v for v in r['records'] if v['kind']=='scene'],'runtime_updates':[v for v in r['records'] if v['kind']=='runtime-write'],'cleanup_changed_pixels':cleanup,'original_and_experiment_hashes_match':checks,'experiment_errors':run['errors'],'runtime_error':r.get('error'),'cleanup_ack':run['cleanup_ack'],'external_stock_interface_fullarea_proven':False,'scope':r['scope']}
result['experiment_completed_cleanly']=not run['errors'] and not r.get('error') and not r.get('debug_cleanup_error') and not r.get('resource_cleanup_error') and all(checks.values()) and not any(cleanup.values()) and run['cleanup_ack']
(a.experiment/'runtime-analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if not result['experiment_completed_cleanly']:raise SystemExit(2)
