"""Compiled ARM pixel/control fixture; native graphics boundaries explicitly stubbed.

This catches component ABI, barcode/pixel and state-accounting errors before a
paired-renderer run; it is not GPU, real ownership, scheduling or cleanup proof.
"""
import argparse,json,sys,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R4,UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_LR,UC_ARM_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native
from expected import FIELDS,decode_state,expected_frame,MAGIC,STATE_BYTES
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
n=Native(a.image.read_bytes());manifest=json.loads((a.build/'patches.json').read_text());entry=int(manifest['symbols']['native_tick'],16)
n.u.mem_write(0xb1e200,(a.build/'component.bin').read_bytes())
w=0x3000000;prop=0x3010000;vt=0x3011000;wr=[0x3020000,0x3020100,0x3020200];bitmaps=[0x3021000,0x3021100,0x3021200];pixels=[0x3100000,0x3140000,0x3180000]
s={key:0 for key in FIELDS};s.update(magic=MAGIC,version=1,widget=w,phase=1,divider=1,limit=32,property=prop,allocations=2,owned_bytes=2*(408*132*4+44),live_gpu_images=3,private_owners=3)
for i,suffix in enumerate(('original','b','c')):
 for prefix,value in [('wrapper',wr[i]),('bitmap',bitmaps[i]),('pixels',pixels[i]),('owner',wr[i]),('held',1)]:s[f'{prefix}_{suffix}']=value
 n.words(wr[i]+0x10,2 if i==0 else 1);n.words(wr[i]+0x24,bitmaps[i])
n.words(w+0x24,prop);n.u.mem_write(w+0x18,bytes([0x5c,0,0,0,1,0]));n.words(prop+4,vt);n.words(prop+0x34,wr[0]);n.words(vt+0x74,0x600000);n.words(vt+0x64,0x600004)
n.u.mem_write(w+0x30,struct.pack('<'+'I'*len(FIELDS),*(s[x] for x in FIELDS)))
calls=[]
TLS_SENTINEL=0x300abcd
n.u.reg_write(UC_ARM_REG_R4,TLS_SENTINEL)
def hook(u,pc,size,data):
 if pc not in (0x297fe2,0x19fb74,0x365ce0,0x365bd0,0x19fcfc,0x2141e2,0x600000,0x600004,0x366d38):return
 assert u.reg_read(UC_ARM_REG_R4)==TLS_SENTINEL,(hex(pc),hex(u.reg_read(UC_ARM_REG_R4)))
 r=[u.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)];calls.append([hex(pc),*[hex(x) for x in r]])
 if pc==0x2141e2:
  old=n.word(r[0]);new=n.word(r[1]);n.words(r[0],new)
  if r[0]==prop+0x34 and old!=new:
   if old:n.words(old+0x10,n.word(old+0x10)-1)
   if new:n.words(new+0x10,n.word(new+0x10)+1)
 if pc==0x366d38:n.words(r[0]+0x10,n.word(r[0]+0x10)-1)
 u.reg_write(UC_ARM_REG_R0,1);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
n.u.hook_add(UC_HOOK_CODE,hook)
verified=[]
for frame in range(32):
 n.call(entry,w)
 assert n.u.reg_read(UC_ARM_REG_R4)==TLS_SENTINEL
 state=decode_state(bytes(n.u.mem_read(w+0x30,STATE_BYTES)));assert state['frames']==frame+1 and state['error']==0,state
 target=pixels[1+frame%2];actual=bytes(n.u.mem_read(target,408*132*4));assert actual==expected_frame(frame).tobytes(),frame
 verified.append(frame)
n.call(entry,w);state=decode_state(bytes(n.u.mem_read(w+0x30,STATE_BYTES)))
assert state['phase']==2 and state['private_owners']==0 and state['live_gpu_images']==0 and state['owned_bytes']==0 and state['allocations']==state['frees']==2,state
assert n.word(prop+0x34)==wr[0]
report=dict(verified_frames=verified,state_after_cleanup=state,compiled_symbols=manifest['symbols'],stubbed_call_count=len(calls),native_tls_preserved_every_call=True,scope=__doc__)
(a.build/'compiled-fixture.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
