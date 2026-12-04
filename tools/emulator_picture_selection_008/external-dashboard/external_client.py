"""External B00E sender plus read-only evidence collection; no debugger."""
import hashlib,json,os,socket,struct,sys,threading,time
from pathlib import Path
from PIL import Image
from qmp_read import QMP
from heap_stats import PHYSICAL_BIAS,heap_stats,snapshot_reader
from frames import frame

def exercise(ctx):
 root,work,out,exchange=(ctx[k] for k in ('root','work','out','exchange'))
 sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from ric_resource import encode_bitmap_body
 from ric_rle32 import encode_bgra
 build=Path(os.environ['AUTONATIVE_BUILD']);config=json.loads((build/'patches.json').read_text())
 art=Path(os.environ['EXTERNAL_DASHBOARD_ART']);records=[];observations=[];matches={};errors=[];states=[];heaps=[]
 q=QMP(ctx['qmp_path'],out/'qmp-commands.jsonl');state_va=None;seq=0;wire=None;owned=set()
 report={'scope':'Modified emulator application; external B00E numeric input; full-area native callback adapter. Simulated telemetry. No car deployment.','records':records}
 images={i:frame(art,i) for i in range(24)}
 expected={hashlib.sha256(im.convert('RGB').tobytes()).hexdigest():i for i,im in images.items()}
 for i,im in images.items():im.save(out/f'expected-{i:02d}.png')
 def readn(n):
  b=b''
  while len(b)<n:
   v=wire.recv(n-len(b))
   if not v:raise EOFError('receiver closed')
   b+=v
  return b
 def call(method,body):
  nonlocal seq
  seq+=1;packet=struct.pack('>HHIHHBBBB',0xb00e,method,len(body)+8,0x5348,seq,1,1,0,0)+body
  (out/f'wire-{seq:03d}-tx.bin').write_bytes(packet);beg=time.monotonic();wire.sendall(packet)
  for _ in range(100):
   h=readn(16);svc,m,l,c,s,p,i,k,rc=struct.unpack('>HHIHHBBBB',h);assert 8<=l<=65544
   b=readn(l-8);(out/f'wire-{seq:03d}-rx-{_:02d}.bin').write_bytes(h+b)
   if svc==0xffff:continue
   if s!=seq:continue
   assert (svc,m,c,p,i,k,rc)==(0xb00e,method,0x5348,1,1,128,0),(h.hex(),b.hex())
   records.append(dict(method=method,sequence=seq,started=beg,completed=time.monotonic(),body=b.hex()))
   return b
  raise AssertionError('unmatched response')
 def upload(i,ident):
  encoded=encode_bgra(images[i].tobytes('raw','BGRA'))
  assert len(encoded)<=65500
  assert call(3,encode_bitmap_body(100,ident,1,(408,132),encoded))==b''
  owned.add(ident);records[-1].update(expected_generation=sum(r['method']==3 for r in records),completed_wall_ns=time.time_ns(),frame=i,resource_id=ident,rgba_sha256=hashlib.sha256(images[i].tobytes()).hexdigest(),encoded_sha256=hashlib.sha256(encoded).hexdigest(),encoded_bytes=len(encoded))
 def capture(label):
  row={'label':label,'monotonic':time.monotonic(),'exports':{}}
  for display in ('hud','cluster'):
   with (work/f'supra-mid/out/{display}.png').open('rb') as f:blob=f.read();st=os.fstat(f.fileno())
   (out/f'{label}-{display}.png').write_bytes(blob)
   row['exports'][display]={'mtime_ns':st.st_mtime_ns,'sha256':hashlib.sha256(blob).hexdigest()}
  im=Image.open(out/f'{label}-hud.png').convert('RGB').crop((36,54,444,186))
  digest=hashlib.sha256(im.tobytes()).hexdigest();index=expected.get(digest)
  row['frame']=index;row['full_crop_rgb_sha256']=digest
  if index is not None:matches.setdefault(index,[]).append(row)
  observations.append(row);return row
 def state(label):
  owner=struct.unpack('<I',q.read(PHYSICAL_BIAS+int(config['mailbox']['owner_global'],16),4,out/f'{label}-owner.bin'))[0]
  assert 0x1000000<=owner<0x8000000,hex(owner)
  raw=q.read(PHYSICAL_BIAS+owner+config['mailbox']['offset'],config['mailbox']['header_bytes'],out/f'{label}-mailbox.bin')
  mb=dict(zip(config['mailbox']['fields'],struct.unpack('<'+str(len(raw)//4)+'I',raw)));assert mb['magic']==0x58444233
  row={'label':label,'monotonic':time.monotonic(),'mailbox':mb}
  if state_va:
   raw=q.read(PHYSICAL_BIAS+state_va,config['state']['bytes'],out/f'{label}-state.bin')
   row['state']=dict(zip(config['state']['fields'],struct.unpack('<51I',raw)))
   assert row['state']['error']==0,row
  states.append(row);return row
 def heap(label,locate=False):
  nonlocal state_va
  b=q.read(PHYSICAL_BIAS+0x1000000,0x1000000,out/f'{label}-heap.bin')
  try:heaps.append(dict(label=label,**heap_stats(snapshot_reader(b,0x1000000))))
  except ValueError as e:heaps.append(dict(label=label,error=str(e)))
  if locate:
   candidates=[];offset=0
   while True:
    at=b.find(struct.pack('<I',0x33445548),offset)
    if at<0:break
    offset=at+1
    if at>=0x30 and struct.unpack_from('<II',b,at+4)==(1,0x1000000+at-0x30) and struct.unpack_from('<I',b,at-0x30)[0]==0x607f20:candidates.append(0x1000000+at)
   assert len(candidates)==1,candidates
   state_va=candidates[0]
 def observe_for(seconds,prefix):
  start=time.monotonic();i=0
  while time.monotonic()-start<seconds:
   capture(f'{prefix}-{i:03d}');state(f'{prefix}-{i:03d}');i+=1;time.sleep(.12)
 def displays_equal(before,after):
  return {d:Image.open(out/f'{before}-{d}.png').convert('RGB').tobytes()==Image.open(out/f'{after}-{d}.png').convert('RGB').tobytes() for d in ('hud','cluster')}
 try:
  ports=json.loads((work/'supra-mid/run/ports.json').read_text())
  wire=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);wire.settimeout(8)
  fixture=root/'outputs/hud-table-selection-trace-2026-11-30/full-image-wire-01-request.bin'
  p=fixture.read_bytes();assert call(struct.unpack_from('>H',p,2)[0],p[16:])[:4]==struct.pack('>I',100)
  heap('before');state('initial')
  upload(0,0x01000008);state('first-upload')
  exchange(bytes.fromhex('3101a1025c000000'))
  time.sleep(.5);heap('started',True)
  observe_for(1,'initial');state('started')
  assert 0 in matches,('first frame not rendered',states[-1])
  # Fixed cadence producer is independent of screenshot/readonly sampling.
  schedule=[(i,0x01000008+(i%2)) for i in range(1,24)]+[(23,0x01000009)]
  def produce():
   try:
    for index,ident in schedule:
     upload(index,ident);time.sleep(.55)
   except BaseException as e:errors.append(repr(e))
  sender=threading.Thread(target=produce);sender.start()
  observe_for(len(schedule)*.65+1,'stream');sender.join(12);assert not sender.is_alive() and not errors,errors
  assert set(matches)==set(images),(sorted(matches),states[-1])
  heap('after-stream');last=state('after-stream')
  assert last['mailbox']['accepted']==25 and last['mailbox']['busy']==0,last
  if os.environ.get('EXTERNAL_WARNING_CONTROL')=='1':
   from warning_phase import exercise as warning_exercise
   warning=warning_exercise(locals());report['warning_verified']=True
  # Sender silence is different from withdrawal: data exists but becomes stale.
  observe_for(3,'silence');capture('stale');stale=state('stale')
  assert stale['mailbox']['hidden']==1 and stale['mailbox']['age']>=120,stale
  report['stale_displays_equal_baseline']=displays_equal('baseline','stale')
  assert all(report['stale_displays_equal_baseline'].values())
  upload(4,0x01000008);observe_for(1,'resume');assert observations[-1]['frame']==4
  assert call(8,struct.pack('>II',100,0x01000008))==b'';owned.remove(0x01000008)
  observe_for(1,'removed');capture('withdrawn');withdrawn=state('withdrawn')
  assert withdrawn['mailbox']['valid']==0 and withdrawn['mailbox']['removed']==1
  report['removed_displays_equal_baseline']=displays_equal('baseline','withdrawn');assert all(report['removed_displays_equal_baseline'].values())
  # Reuse a removed ID, then the other previously occupied ID, without STOP.
  upload(7,0x01000008);observe_for(.9,'reuse');assert observations[-1]['frame']==7
  upload(9,0x01000009);observe_for(.9,'alternate');assert observations[-1]['frame']==9
  report['passed']=True
 except BaseException as e:
  report['failure']=repr(e)
  (out/'failure-registers.txt').write_text(q.call('human-monitor-command',{'command-line':'info registers'}))
  state('failed');raise
 finally:
  if wire:
   for ident in sorted(owned):
    try:
     assert call(8,struct.pack('>II',100,ident))==b''
     assert call(2,struct.pack('>II',100,ident)+b'\1')==b'\0'
    except BaseException as e:errors.append('resource cleanup '+repr(e))
   # Native List is a shared prebound owner: remove only experiment resources.
   wire.close()
  try:
   exchange(bytes.fromhex('3102a102'));time.sleep(4);capture('cleared');last=state('cleared');heap('cleared')
   report['cleanup_displays_equal_baseline']=displays_equal('baseline','cleared')
   s=last.get('state',{});mb=last['mailbox']
   report['owned_resources_released']=s.get('private_owners')==0 and s.get('live_gpu_images')==0 and s.get('allocations')==s.get('frees')==2 and mb['decoded']==mb['decode_freed'] and mb['length']==0 and mb['valid']==0 and mb.get('encoded_buffer',0)==0 and mb.get('buffer_allocations')==mb.get('buffer_frees') and s.get('cleanup_pending',0)==0 and mb.get('cleanup_pending',0)==0 and mb.get('remove_pending',0)==0
  except BaseException as e:errors.append('display cleanup '+repr(e))
  q.close();report.update(errors=errors,exact_frames=sorted(matches),state_va=state_va)
  for name,data in [('report',report),('observations',observations),('states',states),('heaps',heaps)]:
   (out/f'external-{name}.json').write_text(json.dumps(data,indent=2)+'\n')
 assert not errors,errors
 assert report['owned_resources_released'] and all(report['cleanup_displays_equal_baseline'].values()),report
