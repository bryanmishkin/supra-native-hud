"""Independently check external requests, complete captures, cleanup and image hashes."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from ric_resource import decode_resource_body
from verify_hud_perf_bitmap_008 import render
p=argparse.ArgumentParser();p.add_argument('--experiment',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args();s=a.experiment/'scene'
r=json.loads((s/'external-updates.json').read_text());can=json.loads((s/'combined-report.json').read_text())
packets=[]
for f in sorted(s.glob('live-*-request.bin')):
 b=f.read_bytes();svc,m,l,c,seq,pv,iv,k,rc=struct.unpack('>HHIHHBBBB',b[:16]);assert (svc,pv,iv,k,rc)==(0xb00e,1,1,0,0) and l==len(b)-8
 reply=(s/f.name.replace('request','response')).read_bytes();h=struct.unpack('>HHIHHBBBB',reply[:16]);assert h[:7]==(svc,m,len(reply)-8,c,seq,1,1)
 if (h[7],h[8])!=(128,0):assert m==3 and b[24]==7 and h[7] in (128,129)
 packets.append((m,b[16:]))
start=next(i for i,x in enumerate(packets) if x[0]==3);stream=packets[start:start+56];assert len(stream)==56
focus=[];uploads=[]
for i in range(8):
 block=stream[i*7:(i+1)*7];assert [m for m,_ in block]==[3,2,11,9,9,9,4]
 upload=decode_resource_body(block[0][1]);assert upload['resource_type']==(1 if i%4<2 else 7)
 assert upload['bitmap']['outer_identity_matches'];uploads.append(upload);focus.append(block[5][1])
assert len(set(focus))==1 and focus[0][-4:]!=b'\xff'*4
rgb=lambda name:np.asarray(Image.open(s/name).convert('RGB'))
frames=[rgb(f'external-{i:02d}-hud.png') for i in range(8)]
diff=lambda x,y:int(np.any(x!=y,axis=2).sum())
clean={d:diff(rgb(f'baseline-{d}.png'),rgb(f'final-cleared-{d}.png')) for d in ('hud','cluster')}
ref=rgb('testbmp-before-hud.png')[54:186,36:444]
comparison=[dict(frame=i,kind=uploads[i]['resource_type'],factory_crop_changed_pixels=diff(frames[i][54:186,36:444],ref),custom_crop_changed_pixels=diff(frames[i][54:186,36:444],np.asarray(render(i%2).convert('RGB')))) for i in range(4,8)]
manifest=json.loads(a.manifest.read_text());hashes={name:all(hashlib.sha256((base/name).read_bytes()).hexdigest()==v['source'] for base in (a.original,a.experiment/'work/supra-mid')) for name,v in manifest['files'].items()}
result=dict(frames=8,transactions=len(packets),upload_results=[{k:x[k] for k in ('frame','resource_type','upload_accepted')} for x in r['frames']],normal_bitmap_AB_changed_pixels=diff(frames[0],frames[1]),generic_AB_changed_pixels=diff(frames[2],frames[3]),full_area=comparison,cleanup_changed_pixels=clean,image_hashes_unchanged=hashes,identical_focus_messages=8,debugger_used=False,external_binding_proven=all(x['custom_crop_changed_pixels']==0 for x in comparison),errors=r['errors']+can['errors'])
assert result['normal_bitmap_AB_changed_pixels']>0
assert not any(clean.values()) and all(hashes.values()) and not result['errors']
assert [x['request'] for x in can['results']]==['3102a102','3101a1025c000000','3102a102','3102a102']
(a.experiment/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
