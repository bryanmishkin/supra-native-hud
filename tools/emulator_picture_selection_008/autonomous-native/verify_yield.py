"""Compiled ARM factory-CC yield/resume fixture; native boundaries explicitly stubbed.

This catches component ABI, barcode/pixel and state-accounting errors before a
paired-renderer run; it is not GPU, real ownership, scheduling or cleanup proof.
"""
import argparse,json,sys,struct,hashlib
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R4,UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_LR,UC_ARM_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native
from expected import FIELDS,decode_state,expected_frame,MAGIC,STATE_BYTES
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
image=a.image.read_bytes()
assert hashlib.sha256(image).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e','Expected retained exact008 main image'
n=Native(image);manifest=json.loads((a.build/'patches.json').read_text());entry=int(manifest['symbols']['native_tick'],16)
def decode_state(raw):
 return dict(zip(manifest['state']['fields'],struct.unpack('<'+'I'*(len(raw)//4),raw)))
n.u.mem_write(0xb1e200,(a.build/'component.bin').read_bytes())
w=0x3000000;prop=0x3010000;vt=0x3011000;wr=[0x3020000,0x3020100,0x3020200];bitmaps=[0x3021000,0x3021100,0x3021200];pixels=[0x3100000,0x3140000,0x3180000]
s={key:0 for key in FIELDS};s.update(magic=MAGIC,version=1,widget=w,phase=1,divider=1,limit=32,property=prop,allocations=2,owned_bytes=2*(408*132*4+44),live_gpu_images=3,private_owners=3)
for i,suffix in enumerate(('original','b','c')):
 for prefix,value in [('wrapper',wr[i]),('bitmap',bitmaps[i]),('pixels',pixels[i]),('owner',wr[i]),('held',1)]:s[f'{prefix}_{suffix}']=value
 n.words(wr[i]+0x10,2 if i==0 else 1);n.words(wr[i]+0x24,bitmaps[i])
n.words(w+0x24,prop);n.u.mem_write(w+0x18,bytes([0x5c,0,0,0,1,0]));n.words(prop+4,vt);n.words(prop+0x34,wr[0]);n.words(vt+0x74,0x600000);n.words(vt+0x64,0x600004)
n.u.mem_write(w+0x30,struct.pack('<'+'I'*len(FIELDS),*(s[x] for x in FIELDS)))
node_color=0x3030000;node_bitmap=0x3031000;node_cc=0x3032000
n.words(w+0x28,node_color,node_bitmap);n.u.mem_write(node_bitmap+0x36,b'\1')
control={'requested':0,'node':node_cc}
calls=[]
TLS_SENTINEL=0x300abcd
n.u.reg_write(UC_ARM_REG_R4,TLS_SENTINEL)
def hook(u,pc,size,data):
 if pc not in (0x1a5c00,0x1a5bf4,0x297fe2,0x19fb74,0x365ce0,0x365bd0,0x19fcfc,0x2141e2,0x600000,0x600004,0x366d38):return
 assert u.reg_read(UC_ARM_REG_R4)==TLS_SENTINEL,(hex(pc),hex(u.reg_read(UC_ARM_REG_R4)))
 r=[u.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)];calls.append([hex(pc),*[hex(x) for x in r]])
 result=1
 if pc==0x1a5c00:result=control['requested']
 if pc==0x1a5bf4:result=control['node']
 if pc==0x297fe2:
  n.u.mem_write(w+0x1d,b'\0')
  if bytes(n.u.mem_read(w+0x1c,1))==b'\0':
   n.u.mem_write(node_bitmap+0x36,b'\0');n.u.mem_write(node_color+0x36,b'\0')
 if pc==0x2141e2:
  old=n.word(r[0]);new=n.word(r[1]);n.words(r[0],new)
  if r[0]==prop+0x34 and old!=new:
   if old:n.words(old+0x10,n.word(old+0x10)-1)
   if new:n.words(new+0x10,n.word(new+0x10)+1)
 if pc==0x366d38:n.words(r[0]+0x10,n.word(r[0]+0x10)-1)
 u.reg_write(UC_ARM_REG_R0,result);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
n.u.hook_add(UC_HOOK_CODE,hook)
observations=[]
for label,requested,node,visible,wanted_phase,wanted_frames in [
 ('clear',0,node_cc,0,1,1),('request_before_visible',1,node_cc,0,5,1),
 ('visible_after_request_clears',0,node_cc,1,5,1),('clear_resume',0,node_cc,0,1,2),
 ('unknown_node',0,0,0,5,2),('known_clear_resume',0,node_cc,0,1,3)]:
 control.update(requested=requested,node=node);n.u.mem_write(node_cc+0x36,bytes([visible]));before_property=n.word(prop+0x34)
 n.call(entry,w);state=decode_state(bytes(n.u.mem_read(w+0x30,STATE_BYTES)))
 assert state['phase']==wanted_phase and state['frames']==wanted_frames and state['error']==0,state
 assert state['private_owners']==3 and state['live_gpu_images']==3
 actual_visible=bytes(n.u.mem_read(node_bitmap+0x36,1))[0]
 assert actual_visible==int(wanted_phase==1),(label,actual_visible)
 if wanted_phase==5:assert n.word(prop+0x34)==before_property
 else:
  frame=wanted_frames-1;target=pixels[1+frame%2];assert bytes(n.u.mem_read(target,408*132*4))==expected_frame(frame).tobytes()
 observations.append(dict(case=label,phase=state['phase'],frames=state['frames'],custom_visible=actual_visible,private_owners=state['private_owners']))
# Explicit STOP while yielded must release ownership and prevent spontaneous resume.
control['requested']=1;n.call(entry,w);n.u.mem_write(w+0x1c,b'\0\1');n.call(entry,w)
state=decode_state(bytes(n.u.mem_read(w+0x30,STATE_BYTES)))
assert state['phase']==0 and state['private_owners']==state['live_gpu_images']==state['owned_bytes']==0,state
assert n.word(prop+0x34)==wr[0] and bytes(n.u.mem_read(node_bitmap+0x36,1))==b'\0'
report=dict(scope=__doc__,observations=observations,after_stop=state,native_calls=len(calls),native_tls_preserved_every_call=True)
(a.build/'compiled-yield-fixture.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
