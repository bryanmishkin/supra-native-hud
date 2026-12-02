"""Execute compiled ARM component with explicit failure stubs at native boundaries.

Tests control/ownership/TLS response to simulated native failure returns. This is
NOT actual receiver allocator exhaustion, GPU failure, or paired cleanup proof.
"""
import argparse,json,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import *
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native
from expected import FIELDS,STATE_BYTES,decode_state,MAGIC
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
manifest=json.loads((a.build/'patches.json').read_text());entry=int(manifest['symbols']['native_tick'],16)
image=a.image.read_bytes();blob=(a.build/'component.bin').read_bytes();reports=[]
for scenario,wanted in [('missing_property',1),('missing_original_wrapper',2),('wrong_original_geometry',3),('allocate_first',6),('allocate_second',6),('bind_first',7),('acquire_custom',8),('destroy_inactive',10),('create_inactive',11),('cleanup_destroy_retry',13)]:
 n=Native(image);n.u.mem_write(0xb1e200,blob)
 w=0x3000000;prop=0x3010000;vt=0x3011000;wr=[0x3020000,0x3020100,0x3020200];bm=[0x3021000,0x3021100,0x3021200];px=[0x3100000,0x3140000,0x3180000];TLS=0x300abcd
 state={key:0 for key in FIELDS};state.update(magic=MAGIC,version=1,widget=w)
 n.u.mem_write(w+0x30,struct.pack('<'+'I'*len(FIELDS),*(state[k] for k in FIELDS)))
 n.words(w+0x24,prop);n.words(w+0x10,0x3030000);n.u.mem_write(w+0x18,bytes([0x5c,0,0,0,1,0]));n.words(prop+4,vt);n.words(prop+0x34,wr[0]);n.words(vt+0x74,0x600000);n.words(vt+0x64,0x600004)
 for i in range(3):n.words(bm[i]+0x14,px[i],408,132)
 if scenario=='missing_property':n.words(w+0x24,0)
 if scenario=='missing_original_wrapper':n.words(prop+0x34,0)
 if scenario=='wrong_original_geometry':n.words(bm[0]+0x18,407)
 initial_property_wrapper=n.word(prop+0x34)
 n.words(wr[0]+0x10,1);n.words(wr[0]+0x20,77);n.words(wr[0]+0x24,bm[0])
 refs={wr[0]:1};owners={wr[0]:bm[0]};destroyed=[];detached=[];calls=[];counts={};flags={'used':False};alloc_index=[0]
 def destroy_wrapper(wrapper):
  if wrapper in owners:destroyed.append(owners.pop(wrapper))
 def assign(dst,src):
  old=n.word(dst);new=n.word(src)
  if old==new:return
  if new:refs[new]=refs.get(new,0)+1
  if old:
   refs[old]-=1
   if refs[old]==0:destroy_wrapper(old)
  n.words(dst,new)
  if dst==prop+0x34:
   if old:n.words(old+0x10,n.word(old+0x10)-1)
   if new:n.words(new+0x10,n.word(new+0x10)+1)
 def hook(u,pc,size,data):
  targets=(0x297fe2,0x19fb74,0x19fcfc,0x298330,0x2e9de4,0x2e9dec,0x138640,0x365a4c,0x365b48,0x2141e2,0x366ce0,0x366d38,0x365ce0,0x365bd0,0x365aa0,0x2976a0,0x600000,0x600004)
  if pc not in targets:return
  assert u.reg_read(UC_ARM_REG_R4)==TLS,(scenario,hex(pc),'TLS mismatch')
  x,y,z=[u.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)];calls.append(hex(pc));counts[pc]=counts.get(pc,0)+1;result=1
  if pc==0x297fe2:u.mem_write(w+0x1d,b'\0')
  elif pc==0x298330:result=x
  elif pc==0x2e9de4:result=bm[1 if y==0x5d else 2]
  elif pc==0x2e9dec:detached.append(bm[1 if y==0x5d else 2])
  elif pc==0x138640:
   alloc_index[0]+=1;idx=alloc_index[0]
   result=0 if (scenario=='allocate_first' and idx==1) or (scenario=='allocate_second' and idx==2) else wr[idx]
   if result:refs[result]=0
  elif pc==0x365a4c:u.mem_write(x,b'\0'*44)
  elif pc==0x365b48:
   if scenario=='bind_first' and counts[pc]==1:result=0
   else:n.words(x+0x24,y);owners[x]=y
  elif pc==0x2976a0:destroyed.append(x)
  elif pc==0x365aa0:destroy_wrapper(x)
  elif pc==0x2141e2:assign(x,y)
  elif pc==0x366ce0:
   if scenario=='acquire_custom' and x!=wr[0]:result=0
   else:n.words(x+0x10,n.word(x+0x10)+1);n.words(x+0x20,77)
  elif pc==0x366d38:
   left=n.word(x+0x10)-1;assert left>=0;n.words(x+0x10,left)
   if left==0:
    if scenario=='cleanup_destroy_retry' and x==wr[1] and not flags['used']:result=0;flags['used']=True
    else:n.words(x+0x20,0)
  elif pc==0x365ce0:
   if scenario in ('destroy_inactive','cleanup_destroy_retry') and counts[pc]==1:result=0
   else:n.words(x+0x20,0)
  elif pc==0x365bd0:
   if scenario=='create_inactive':result=0
   else:n.words(x+0x20,77)
  u.reg_write(UC_ARM_REG_R0,result);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 n.u.hook_add(UC_HOOK_CODE,hook);n.u.reg_write(UC_ARM_REG_R4,TLS);n.call(entry,w)
 result=decode_state(bytes(n.u.mem_read(w+0x30,STATE_BYTES)))
 if scenario=='cleanup_destroy_retry':
  assert result['phase']==4 and result['private_owners']==1 and n.word(wr[1]+0x20)==77,result
  quarantined=result.copy();n.call(entry,w);result=decode_state(bytes(n.u.mem_read(w+0x30,STATE_BYTES)))
 if scenario=='cleanup_destroy_retry':assert counts[0x365ce0]==2 and n.word(wr[1]+0x20)==0
 assert result['phase']==3 and result['error']==wanted,result
 assert result['private_owners']==result['live_gpu_images']==result['owned_bytes']==0,result
 assert bytes(n.u.mem_read(w+0x1c,2))==b'\0\0',(scenario,'not disabled/dirty consumed')
 assert n.word(prop+0x34)==initial_property_wrapper and n.u.reg_read(UC_ARM_REG_R4)==TLS
 assert sorted(detached)==sorted(destroyed),(scenario,detached,destroyed)
 reports.append(dict(scenario=scenario,expected_error=wanted,state=result,detached_bitmap_count=len(detached),destroyed_bitmap_count=len(destroyed),native_calls=len(calls),tls_preserved=True,quarantine_retry=scenario=='cleanup_destroy_retry'))
report=dict(scope=__doc__,cases=reports);(a.build/'compiled-fault-fixtures.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':[r['scenario'] for r in reports],'scope':__doc__},indent=2))
