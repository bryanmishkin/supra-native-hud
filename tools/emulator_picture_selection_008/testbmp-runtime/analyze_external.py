"""Verify externally driven image changes without equating ACKs with rendering."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
r=json.loads((a.experiment/'scene/external-updates.json').read_text());manifest=json.loads(a.manifest.read_text())
checks={f:all(hashlib.sha256((base/f).read_bytes()).hexdigest()==v['source'] for base in (a.original,a.experiment/'work/supra-mid')) for f,v in manifest['files'].items()}
result={k:r[k] for k in ('scope','errors','ab_difference','cleanup_changed_pixels')}
result.update(frame_count=len(r['frames']),variant_matches=sum(x['matches_variant_control'] for x in r['frames']),transactions=len([x for x in r['transactions'] if 'method' in x]),transport_retries=[x for x in r['transactions'] if 'create_transport_retry' in x],image_hashes_unchanged=checks)
result['rendering_pass']=len(r['frames'])>=2 and all(x['matches_variant_control'] for x in r['frames']) and r['ab_difference'].get('pixels',0)>0 and not r['errors']
result['clean']=not any(r['cleanup_changed_pixels'].values()) and all(checks.values())
result['fullarea_external_delivery_proven']=False
(a.experiment/'external-analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if not(result['rendering_pass'] and result['clean']):raise SystemExit(2)
