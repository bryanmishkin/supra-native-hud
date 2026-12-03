#!/usr/bin/env python3
"""Replay stock V4 video draws; test pixel/alpha changes within unchanged geometry.
Texture substitutions are host-side composition probes, not external admission proof.
"""
import argparse,copy,hashlib,json,mmap,struct,sys
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--renderer',type=Path,required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(a.renderer));from vivrender import Gpu,Code,run_shader
trace=a.run/'gt.gpu3d';digest=hashlib.sha256(trace.read_bytes()).hexdigest();assert digest=='833994e6e88ea29275cefd5cc91785e346ab7fc045a069bae1013a262caf304b'
marks=json.loads((a.run/'markers.json').read_text());start,end=marks['motion-first'],marks['motion-0000']
class Probe(Gpu):
 mode='original'
 def __init__(self,opt):super().__init__(opt);self.video_draws=[];self.in_video=False
 def draw(self,words):
  video=(self.S(0x2000)&7) and self.S(0x2040)==(480<<16|864)
  if video and not self.skip:
   typ,idx,temps=self.geometry(words);vr=self.S(0x85c);run_shader(Code(self.shader),vr&65535,vr>>16,temps,self.uni(0x5000));out=self.S(0x810)&63;pos=temps[:,out,:].astype(float)
   x=pos[:,0]/pos[:,3]*self.F(0xa00)+self.F(0xa0c);y=pos[:,1]/pos[:,3]*self.F(0xa04)+self.F(0xa10)
   self.video_draws.append({'target':hex(self.color_base()),'stride_pixels':(self.S(0x1434)&0x3ffff)//4,'texture_config':hex(self.S(0x2000)),'blend':hex(self.S(0x1428)),'alpha_test':hex(self.S(0x1420)),'vertices_xy':[[float(x[i]),float(y[i])] for i in idx],'scissor_words':[hex(self.S(v)) for v in (0xc00,0xc04,0xc08,0xc0c)]})
  if video and not self.skip and self.mode!='original':
   raw=np.zeros((480,864,4),np.uint8)
   if self.mode in ('opaque','half-alpha'):
    raw[1:]=[255,0,255,255 if self.mode=='opaque' else 128]
   elif self.mode=='outside-request':
    raw[1:,460:]=[255,0,255,255];raw[238:]=[255,0,255,255]
   self.mem[self.S(0x2400)]=raw.tobytes()
  super().draw(words)
def commands(g,data,lo,hi):
 while lo<hi:
  kind,addr,n=struct.unpack_from('<cII',data,lo);fixed=bool(n>>31);n&=0x7fffffff;off=lo+9;lo=off+n*(1 if kind==b'M' else 4);assert lo<=hi
  if kind==b'M':g.mem[addr]=data[off:lo]
  elif kind==b'S':g.load(addr,struct.unpack_from(f'<{n}I',data,off),fixed)
  elif kind==b'D':g.draw(struct.unpack_from(f'<{n}I',data,off))
def capture(g,size):return np.uint8(np.clip(g.lastby[size][::-1,:,:3],0,1)*255+.5)
def diff(a,b):
 mask=np.any(a!=b,axis=2);ys,xs=np.nonzero(mask)
 return {'pixels':int(mask.sum()),'bounds':None if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]}
opts=dict(dis=False,every=10**9,min_height=100,linear_tex=False,nocull=False,flip=True,rot=False,gpu=False)
result={'scope':__doc__,'trace_sha256':digest,'cases':[]};images={}
with trace.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
 seed=Probe(opts);seed.skip=True;commands(seed,data,0,8194712);seed.skip=False;commands(seed,data,8194712,start);seed.video_draws=[]
 for mode in ['original','transparent','opaque','half-alpha','outside-request']:
  g=copy.deepcopy(seed);g.mode=mode;commands(g,data,start,end)
  pair={name:capture(g,size) for name,size in [('cluster',(1280,480)),('hud',(480,240))]};images[mode]=pair
  for name,im in pair.items():Image.fromarray(im).save(a.out/f'{mode}-{name}.png')
  row={'mode':mode,'video_draws':g.video_draws}
  if mode=='original':
   row['retained_capture_difference']={name:diff(im,np.array(Image.open(a.run/'captures'/f'motion-0000-{name}.png').convert('RGB'))) for name,im in pair.items()}
   assert all(v['pixels']==0 for v in row['retained_capture_difference'].values()),row
  result['cases'].append(row)
for row in result['cases']:
 row['versus_transparent']={n:diff(im,images['transparent'][n]) for n,im in images[row['mode']].items()}
 assert row['versus_transparent']['hud']['pixels']==0
expected=images['opaque']['cluster'].astype(float)*(128/255)+images['transparent']['cluster'].astype(float)*(127/255)
error=np.abs(images['half-alpha']['cluster'].astype(float)-expected)
result['alpha_check']={'maximum_channel_error':float(error.max()),'pixels_above_one_level':int(np.any(error>1,axis=2).sum())}
assert result['alpha_check']['pixels_above_one_level']==0
assert all(c['video_draws']==result['cases'][0]['video_draws'] for c in result['cases'])
result['retained_cleanup']={n:diff(np.array(Image.open(a.run/'captures'/f'baseline-{n}.png').convert('RGB')),np.array(Image.open(a.run/'captures'/f'cleared-{n}.png').convert('RGB'))) for n in ('cluster','hud')}
assert all(v['pixels']==0 for v in result['retained_cleanup'].values())
(a.out/'composition.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
