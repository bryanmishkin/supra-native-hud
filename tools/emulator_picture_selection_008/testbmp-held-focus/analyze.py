"""Audit actual wire records and screenshots; never promote list icons to TestBmp."""
import argparse,hashlib,json,struct
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
s=a.experiment/'scene';r=json.loads((s/'external-updates.json').read_text());can=json.loads((s/'combined-report.json').read_text())
packets=[]
for f in sorted(s.glob('live-*-request.bin')):
 b=f.read_bytes();h=struct.unpack('>HHIHHBBBB',b[:16]);assert h[0]==0xb00e and h[2]==len(b)-8
 packets.append((h[1],b[16:]))
start=next(i for i,x in enumerate(packets) if x[0]==3)
# Seven operations per frame: upload, presence, table, two selections, same focus, refresh.
stream=packets[start:start+7*40];assert len(stream)==280
focus=[];by_id={}
for i in range(40):
 block=stream[i*7:(i+1)*7];assert [m for m,_ in block]==[3,2,11,9,9,9,4]
 by_id.setdefault(block[0][1][4:8],set()).add(hashlib.sha256(block[0][1][8:]).hexdigest())
 focus.append(block[5][1]);assert struct.unpack('>I',block[0][1][4:8])[0]==0x01000008+i%2
assert len(set(focus))==1
assert len(by_id)==2 and all(len(x)==2 for x in by_id.values())
assert focus[0][-4:]!=b'\xff'*4
# Whole screenshot controls and complete TestBmp ROI checked independently of sender booleans.
def rgb(f):return np.asarray(Image.open(f).convert('RGB'))
controls={0:rgb(s/'external-00-hud.png'),1:rgb(s/'external-01-hud.png')}
matches=[bool(np.array_equal(rgb(s/f'external-{i:02d}-hud.png'),controls[(0,1,1,0)[i%4]])) for i in range(40)]
clean={d:int(np.any(rgb(s/f'baseline-{d}.png')!=rgb(s/f'final-cleared-{d}.png'),axis=2).sum()) for d in ('hud','cluster')}
manifest=json.loads(a.manifest.read_text())
hashes={f:all(hashlib.sha256((base/f).read_bytes()).hexdigest()==v['source'] for base in (a.original,a.experiment/'work/supra-mid')) for f,v in manifest['files'].items()}
active=(s/'testbmp-before-hud.png').exists();roi_equal=[];source_matches=[]
if active:
 import sys
 sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
 from verify_hud_perf_bitmap_008 import render
 before=rgb(s/'testbmp-before-hud.png')[54:186,36:444]
 for i in range(40):
  crop=rgb(s/f'external-{i:02d}-hud.png')[54:186,36:444]
  roi_equal.append(bool(np.array_equal(crop,before)))
  source_matches.append(bool(np.array_equal(crop,np.asarray(render((0,1,1,0)[i%4]).convert('RGB')))))
result=dict(frames=40,identical_active_focus_publications=len(focus),focus_withdrawals_in_stream=0,stream_methods_verified=True,reused_ids_changed_source=True,variant_matches=sum(matches),distinct_controls=not np.array_equal(controls[0],controls[1]),testbmp_active=active,testbmp_unchanged_frames=sum(roi_equal) if active else None,testbmp_matches_uploaded_frames=sum(source_matches) if active else None,final_cleanup_changed_pixels=clean,image_hashes_unchanged=hashes,diagnostic_operations=can['results'],fullarea_external_binding_proven=active and all(source_matches),continuous_flicker_free_proven=False,errors=r['errors']+can['errors'])
# Requests list holds setup/cleanup only; any in-stream operation would appear here.
expected=['3102a102','3101a1025c000000','3102a102','3102a102'] if active else ['3102a102','3102a102']
assert [x['request'] for x in can['results']]==expected
assert not any(clean.values()) and all(hashes.values()) and not result['errors']
if not active:assert all(matches) and result['distinct_controls']
(a.experiment/'held-focus-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
