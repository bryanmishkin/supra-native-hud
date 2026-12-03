"""Observe actual shader reads and display resolves in retained emulator GPU chunks."""
import argparse, collections, hashlib, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--run',type=Path,required=True);a=p.parse_args()
root=a.root.resolve();run=a.run.resolve();sys.path.insert(0,str(root/'work/hmiemu-reference/hmiemu/run'))
from vivrender import Gpu
out=run/'gpu-observed-v2';out.mkdir(exist_ok=False)
samples=[];displays=[];chunks=sorted((run/'gpu-spool').glob('*.chk'));assert [p.name for p in chunks]==[f'{i:08d}.chk' for i in range(1,len(chunks)+1)]
class Observer(Gpu):
 def sample(self,unit,uv):
  size=self.S(0x2040+4*unit);address=self.S(0x2400+4*unit)
  if (size&65535,size>>16)==(864,480):
   key=(self.ndraw,address,self.color_base())
   if key not in self.seen_samples:
    self.seen_samples.add(key);raw=self.read(address,3456+4)
    samples.append({'chunk':self.chunk,'draw':self.ndraw,'source':hex(address),'target':hex(self.color_base()),'header':raw[:28].hex() if raw else None,'frame_id':int.from_bytes(raw[:2],'big') if raw else None,'plane':raw[4] if raw else None,'first_pixel':raw[3456:3460].hex() if raw else None})
  return super().sample(unit,uv)
 def resolve(self):
  before={k:id(v) for k,v in self.lastby.items()};super().resolve()
  for size,arr in self.lastby.items():
   if id(arr)==before.get(size):continue
   im=np.uint8(np.clip(arr[::-1,:,:3],0,1)*255+.5);sig=hashlib.sha256(im.tobytes()).hexdigest()
   # Retain changed output only; every resolve is still counted in the report.
   changed=self.last_hash.get(size)!=sig;self.last_hash[size]=sig
   red=int(((im[:,:,0].astype(int)-im[:,:,2].astype(int)>70)&(im[:,:,0]>100)).sum());blue=int(((im[:,:,2].astype(int)-im[:,:,0].astype(int)>70)&(im[:,:,2]>100)).sum())
   rec={'chunk':self.chunk,'draw':self.ndraw,'size':size,'sha256':sig,'changed':changed,'red_pixels':red,'blue_pixels':blue}
   if changed and size[0] in (480,800):
    filename=f'hud-{len(displays):04d}.png';Image.fromarray(im).save(out/filename);rec['file']=filename
   displays.append(rec)
opt=dict(dis=False,every=10**9,min_height=100,linear_tex=False,nocull=False,flip=True,rot=False,gpu=False)
g=Observer(opt);g.seen_samples=set();g.last_hash={};digest=hashlib.sha256();identities=[]
pending=b''
for chunk in chunks:
 g.chunk=chunk.name;raw=chunk.read_bytes();digest.update(raw);identities.append({'file':chunk.name,'sha256':hashlib.sha256(raw).hexdigest()});data=pending+raw;o=0
 while o+9<=len(data):
  kind,address,n=struct.unpack_from('<cII',data,o);fixed=bool(n>>31);n &= 0x7fffffff;start=o+9;end=start+n*(1 if kind==b'M' else 4)
  if end>len(data):break
  o=end
  if kind==b'M':g.mem[address]=data[start:o]
  elif kind==b'S':g.load(address,struct.unpack_from(f'<{n}I',data,start),fixed)
  elif kind==b'D':g.draw(struct.unpack_from(f'<{n}I',data,start))
  else:raise ValueError(kind)
 pending=data[o:]
 if int(chunk.stem)%25==0:print(chunk.name,'samples',len(samples),'displays',len(displays),flush=True)
result={'incomplete_tail_bytes':len(pending),'trace_sha256':digest.hexdigest(),'chunks':identities,'shader_samples':samples,'display_resolves':displays,'unique_sampled_frame_ids':len({s['frame_id'] for s in samples}),'scope':'Host replay of unchanged guest GPU commands; actual shader sample callbacks, not configured sampler inventory. No source replacement or geometry change. File-backed CSI upstream boundary remains.'}
(out/'report.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'sampled_frames':result['unique_sampled_frame_ids'],'samples':len(samples),'resolves':len(displays)}))
