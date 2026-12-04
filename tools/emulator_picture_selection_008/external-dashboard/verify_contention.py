"""Deterministic ARM adapter interleavings; native RIC and TestBmp controls.

Only this CPU fixture writes the lock to schedule contention. Graphics, decoder
and OS allocation boundaries are disclosed models. Paired runs separately prove
real native rendering; this fixture is not a screenshot/admission claim.
"""
import argparse, hashlib, json, struct, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_perf_resource_008 import Resource,SERVICE,APP,CONTROLLER,SHA
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra,decode_bgra
from verify_hud_perf_bitmap_008 import render

WIDGET,PROP,VT,NODE,NODE2,CC,DATA=0x4a00000,0x4a01000,0x4a01200,0x4a01300,0x4a01400,0x4a01500,0x4a01600
SIZE=408*132*4

def verify(image,build,out,baseline=False):
 code=image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
 m=json.loads((build/'patches.json').read_text());n=Resource(code)
 for patch in m['patches']:n.u.mem_write(int(patch['address'],16),bytes.fromhex(patch['after']))
 n.u.mem_map(0xf60000,0x10a0000);n.u.mem_map(0x2054000,0x1000)
 n.words(0x2054718,APP-0xcf078);n.words(APP,0x61a32c);n.words(APP+0x110,0x3020000,CONTROLLER);n.words(CONTROLLER,0x61af38)
 n.words(SERVICE,0x51abcc);n.u.mem_write(SERVICE+0x58,b'\1');n.words(SERVICE+0x5c,100,APP);n.words(SERVICE+0x68,0x3030000)
 stride=struct.unpack_from('<I',code,0x2bf800-65536)[0]
 for i in range(10):n.words(CONTROLLER+0x49c+i*stride+0x1c,0x14000)
 n.words(0xf23a84,SERVICE,SERVICE);n.words(0x4500000+0x88,0x502b80);n.call(0x161e2b)
 mb=APP-0xcf078+m['mailbox']['offset'];n.words(mb,0x58444233)
 sf=m['state']['fields'];mf=m['mailbox']['fields'];sa=WIDGET+0x30
 def sd():return dict(zip(sf,struct.unpack('<51I',n.u.mem_read(sa,204))))
 def md():return dict(zip(mf,struct.unpack('<'+'I'*len(mf),n.u.mem_read(mb,len(mf)*4))))
 def alloc(count):
  p=n.heap;n.heap+=(count+15)&~15;assert n.heap<0x3e00000;n.u.mem_write(p,bytes(count));return p
 def bitmap(pixels=None):
  b=alloc(0x30);p=alloc(SIZE);n.words(b+0x14,p,408,132)
  if pixels:n.u.mem_write(p,pixels)
  return b
 original_b=bitmap(bytes([1,2,3,255])*(408*132));original_w=alloc(0x2c)
 n.words(original_w+0x10,1);n.words(original_w+0x24,original_b)
 n.words(WIDGET,0x607f20);n.words(WIDGET+0x10,0x4a01700);n.words(WIDGET+0x24,PROP,NODE,NODE2)
 n.words(PROP+4,VT);n.words(PROP+0x34,original_w);n.words(VT+0x74,0x4a10001)
 n.u.mem_write(WIDGET+0x18,bytes.fromhex('5c0000000000'))
 models=[]
 def graphics(uc,address,size,data):
  r=[uc.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
  ret=0
  if address in (0x19fb74,0x19fcfc,0x2e9dec):pass
  elif address==0x1a5c00:ret=0
  elif address==0x1a5bf4:ret=CC
  elif address==0x4a10000:ret=1
  elif address==0x29803c:
   visible=n.u.mem_read(WIDGET+0x1c,1)[0];n.u.mem_write(NODE2+0x36,bytes([visible]));n.u.mem_write(NODE+0x36,b'\0')
  elif address==0x298330:ret=r[0]
  elif address==0x2e9de4:ret=bitmap()
  elif address==0x365a4c:pass
  elif address==0x365b48:n.words(r[0]+0x24,r[1]);ret=1
  elif address==0x365bd0:n.words(r[0]+0x20,0xabc);ret=1
  elif address==0x365ce0:n.words(r[0]+0x20,0);ret=1
  elif address==0x366ce0:n.words(r[0]+0x10,n.word(r[0]+0x10)+1);ret=1
  elif address==0x366d38:
   assert n.word(r[0]+0x10)>0
   n.words(r[0]+0x10,n.word(r[0]+0x10)-1);ret=1
   if n.word(r[0]+0x10)==0:n.words(r[0]+0x20,0)
  elif address==0x2141e2:
   old,new=n.word(r[0]),n.word(r[1]);n.words(r[0],new)
   if r[0]==PROP+0x34 and old!=new:
    if old:n.words(old+0x10,n.word(old+0x10)-1)
    if new:n.words(new+0x10,n.word(new+0x10)+1)
  elif address==0x257e88:
   assert r[1:3]==[408,132];ret=bitmap(decode_bgra(bytes(n.u.mem_read(r[0],r[3])),408*132))
  elif address==0x2976a0:n.frees.append(n.word(r[0]+0x14));n.frees.append(r[0])
  else:return
  models.append(hex(address));uc.reg_write(UC_ARM_REG_R0,ret);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 n.u.hook_add(UC_HOOK_CODE,graphics)
 out.mkdir(exist_ok=False);events=[];ident=0x01000008
 def record(label):
  r=dict(label=label,state=sd(),mailbox=md(),visible=[n.u.mem_read(x+0x36,1)[0] for x in (NODE,NODE2)],frees=list(n.frees))
  events.append(r);(out/'events.json').write_text(json.dumps(events,indent=2)+'\n');return r
 def call(entry,*args):n.u.reg_write(UC_ARM_REG_R4,0x3005000);return n.call(entry,*args)
 def tick():call(int(m['symbols']['native_tick'],16),WIDGET)
 def control(on):
  n.u.mem_write(DATA,bytes([0x5c,0,0,0,int(on)]));call(int(m['symbols']['native_control'],16),WIDGET,0xae,DATA)
 def message(method,body):
  request,wire=0x4600000,0x4700000;n.u.mem_write(request,bytes(0x30));n.u.mem_write(wire,bytes(16)+body)
  n.u.mem_write(request,struct.pack('<HH',0xb006,method));n.words(request+12,len(body)+8);n.words(request+24,wire,16)
  end={3:0x163d46,8:0x165fbe}[method]
  for reg,value in ((UC_ARM_REG_R0,0x4500000),(UC_ARM_REG_R1,request),(UC_ARM_REG_R2,0),(UC_ARM_REG_R4,0x3005000),(UC_ARM_REG_SP,0x31fe000),(UC_ARM_REG_LR,0x31ff000)):n.u.reg_write(reg,value)
  n.u.emu_start(0x1634cb,end,count=10000000);assert n.u.reg_read(UC_ARM_REG_PC)==end
 def upload(i=0,id=ident):message(3,encode_bitmap_body(100,id,1,(408,132),encode_bgra(render(i).tobytes('raw','BGRA'))))
 def remove(id=ident):message(8,struct.pack('>II',100,id))
 def lock(value):n.words(mb+4,value)
 def shown(i):
  wrapper=n.word(PROP+0x34);b=n.word(wrapper+0x24);p=n.word(b+0x14)
  assert bytes(n.u.mem_read(p,SIZE))==render(i).tobytes('raw','RGBA')
  assert sd()['phase']==1 and sd()['displayed_frame']==md()['generation'] and md()['consumed']==md()['generation']
 try:
  tick();upload();control(True);tick();shown(0);record('started')
  lock(1);remove();tick();r=record('remove-while-locked')
  assert r['mailbox']['valid']==1
  if not baseline:assert r['mailbox']['remove_pending']==1
  lock(0);tick();r=record('remove-after-unlock')
  if baseline:assert r['mailbox']['valid']==1 and r['state']['phase']==1
  else:assert r['mailbox']['valid']==0 and r['mailbox']['remove_pending']==0 and r['visible']==[0,0]
  upload(1);tick();shown(1);record('removed-id-reused')
  if not baseline:
   lock(1);remove();lock(0);upload(0);tick();shown(0);assert md()['remove_pending']==0;record('reuse-before-removal-drain-tick')
  ptr=md()['encoded_buffer'];count=sd()['cleanup_count'];lock(1);control(False)
  for _ in range(3):tick()
  r=record('stop-while-locked')
  assert md()['encoded_buffer']==ptr and n.frees.count(ptr)==0
  if baseline:
   assert sd()['phase']==0 and sd()['cleanup_count']>count
   result=dict(observed_old_bugs=True,removal_lost_after_unlock=True,stop_claimed_complete_with_encoded_buffer=True)
  else:
   assert sd()['phase']==4 and sd()['cleanup_pending']==md()['cleanup_pending']==1 and sd()['cleanup_count']==count
   lock(0);upload(1);assert md()['cleanup_blocked_uploads']==1
   record('new-upload-blocked-until-cleanup');tick();r=record('stop-after-unlock')
   assert sd()['phase']==0 and sd()['cleanup_pending']==md()['cleanup_pending']==md()['encoded_buffer']==0
   assert sd()['private_owners']==sd()['live_gpu_images']==sd()['owned_bytes']==0
   assert n.frees.count(ptr)==1 and md()['buffer_allocations']==md()['buffer_frees']==1
   for _ in range(3):tick()
   assert n.frees.count(ptr)==1
   upload(1);control(True);tick();shown(1);record('restart-and-id-reuse')
   upload(0,ident+1);tick();shown(0)
   lock(1);remove();tick();lock(0);tick();shown(0)
   assert md()['valid']==1 and md()['id']==ident+1;record('neighbor-removal-preserves-current')
   upload(1);tick();shown(1)
   lock(1);remove();remove(ident+1);control(False);tick();r=record('removal-and-stop-pending')
   assert md()['remove_pending']==3 and md()['cleanup_pending']==sd()['cleanup_pending']==1
   lock(0);tick();r=record('both-pending-applied')
   assert md()['remove_pending']==md()['cleanup_pending']==md()['encoded_buffer']==0
   assert md()['buffer_allocations']==md()['buffer_frees']==2
   upload(0);control(False);tick();r=record('stop-before-display-start')
   assert md()['encoded_buffer']==0 and md()['buffer_allocations']==md()['buffer_frees']==3
   upload(1);lock(1);remove();tick();assert md()['remove_pending']==1
   lock(0);tick();assert md()['remove_pending']==md()['valid']==0;record('removal-while-unselected')
   control(False);tick();assert md()['buffer_allocations']==md()['buffer_frees']==4
   assert sd()['private_owners']==sd()['live_gpu_images']==sd()['owned_bytes']==0
   assert md()['encoded_buffer']==md()['remove_pending']==md()['cleanup_pending']==sd()['cleanup_pending']==0
   record('final-cleanup')
   result=dict(passed=True,eventual_removal=True,cleanup_stays_pending=True,no_cleanup_claim_with_buffer=True,
    upload_blocked_until_cleanup=True,restart_and_resource_reuse=True,pending_old_removal_does_not_erase_new_upload=True,
    combined_remove_stop=True,neighbor_removal_preserves_current=True,two_pending_ids_drained=True,
    stop_before_display_start=True,removal_while_unselected=True,encoded_buffers_allocated_and_freed=4)
  result.update(scope=__doc__,component_sha256=m['component_sha256'],original_sha256=SHA,
    verifier_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    final_state=sd(),final_mailbox=md(),modeled_native_boundaries=sorted(set(models)),native_control_and_ric_executed=True,events=events)
  (out/'report.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('events','modeled_native_boundaries')},indent=2))
 except BaseException as e:
  record('failure');(out/'failure.json').write_text(json.dumps({'error':repr(e),'events':events},indent=2)+'\n');raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline',action='store_true');a=p.parse_args();verify(a.image,a.build,a.output,a.baseline)
