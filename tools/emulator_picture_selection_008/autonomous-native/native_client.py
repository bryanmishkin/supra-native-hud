"""External start/stop and read-only observation of the isolated native loop."""
import json,os,struct,time,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from qmp_read import QMP
from heap_stats import heap_stats,snapshot_reader,PHYSICAL_BIAS

def exercise(ctx):
 root,work,out,exchange,shot=(ctx[k] for k in ('root','work','out','exchange','shot'))
 build=Path(os.environ['AUTONATIVE_BUILD']).resolve();patch=json.loads((build/'patches.json').read_text())
 fields=patch['state']['fields'];state_size=patch['state']['bytes'];base=np.asarray(Image.open(build/'base.png').convert('RGBA')).copy()
 q=QMP(ctx['qmp_path'],out/'qmp-commands.jsonl');telemetry=out/'native-telemetry.jsonl';frames=[];samples=[];heaps=[];errors=[];state_va=None;seen=set()
 def emit(row):
  with telemetry.open('a') as f:f.write(json.dumps(row)+'\n')
 def expected(frame):
  a=base.copy();a[116:130,20:188]=[0,0,0,255]
  for bit in range(16):a[119:127,20+bit*10:28+bit*10]=[95 if (frame>>bit)&1 else 0]*3+[255]
  a[8:24,20:348]=[0,0,0,255];x=20+(frame%32)*10;a[8:24,x:x+8]=[95,95,95,255]
  return Image.fromarray(a)
 def full_snapshot(label):
  path=out/f'{label}-heap.bin';b=q.read(PHYSICAL_BIAS+0x1000000,0x1000000,path)
  try:h=heap_stats(snapshot_reader(b,0x1000000));h.update(label=label,monotonic=time.monotonic());heaps.append(h)
  except ValueError as e:heaps.append(dict(label=label,error=str(e),monotonic=time.monotonic()))
  return b
 def locate():
  b=full_snapshot('discover');magic=struct.pack('<I',int(patch['state']['magic'],16));candidates=[];offset=0
  while True:
   at=b.find(magic,offset)
   if at<0:break
   offset=at+1
   if at>=0x30 and at+state_size<=len(b):
    vals=struct.unpack('<'+str(state_size//4)+'I',b[at:at+state_size]);v=0x1000000+at
    if vals[1]==1 and vals[2]==v-0x30 and struct.unpack_from('<I',b,at-0x30)[0]==0x607f20:candidates.append(v)
  assert len(candidates)==1,('native-state-candidates',candidates)
  return candidates[0]
 def state(label):
  data=q.read(PHYSICAL_BIAS+state_va,state_size,out/f'{label}-state.bin');row=dict(zip(fields,struct.unpack('<'+str(state_size//4)+'I',data)))
  assert row['magic']==int(patch['state']['magic'],16) and row['widget']==state_va-0x30
  row.update(monotonic=time.monotonic(),event='sample',phase_name={0:'idle',1:'running',2:'complete',3:'fault',4:'quarantined'}.get(row['phase'],'unknown'))
  samples.append(row);emit(dict(row,phase=row['phase_name'],completed_frame=row['frames']));return row
 def capture(label):
  shot(label)
  with Image.open(out/f'{label}-hud.png') as im:a=np.asarray(im.convert('RGB'))[54:186,36:444].copy()
  frame=sum((int(a[122,24+i*10,0])>40)<<i for i in range(16));im=expected(frame);match=bool(np.array_equal(a,np.asarray(im.convert('RGB'))))
  if match and frame not in seen:
   seen.add(frame);name=f'expected-{frame:05d}.png';im.save(out/name);frames.append(dict(frame=frame,monotonic=time.monotonic(),hud=f'{label}-hud.png',expected=name))
  return dict(frame=frame,exact=match)
 try:
  # Verify the observation mapping against the immutable original tick bytes.
  code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
  assert q.read(PHYSICAL_BIAS+0x297fe2,16,out/'mapping-check.bin')==code[0x297fe2-0x10000:0x297fe2-0x10000+16]
  full_snapshot('baseline')
  exchange(bytes.fromhex('3101a1025c000000'));time.sleep(3);state_va=locate()
  started=time.monotonic();duration=float(os.environ.get('AUTONATIVE_DURATION','75'));period=float(os.environ.get('AUTONATIVE_CAPTURE_PERIOD','.25'));i=0;last_heap=started
  while time.monotonic()-started<duration:
   at=time.monotonic();s=state(f'sample-{i:05d}');result=capture(f'native-{i:05d}')
   if i%20==0:
    print(json.dumps(dict(sample=i,native_frames=s['frames'],phase=s['phase_name'],error=s['error'],capture=result)),flush=True)
    registers=q.call('human-monitor-command',{'command-line':'info registers'})
    (out/f'sample-{i:05d}-registers.txt').write_text(registers)
   if s['error']:raise RuntimeError('Native component error '+str(s['error']))
   if time.monotonic()-last_heap>=15:full_snapshot(f'running-{i:05d}');last_heap=time.monotonic()
   i+=1;time.sleep(max(0,period-(time.monotonic()-at)))
 except BaseException as e:
  errors.append('experiment '+repr(e))
  raise
 finally:
  try:
   exchange(bytes.fromhex('3102a102'));time.sleep(4);shot('native-cleared')
   if state_va:
    s=state('stopped');emit(dict(s,event='stopped',phase=s['phase_name'],completed_frame=s['frames']))
   full_snapshot('cleared')
  except Exception as e:errors.append('cleanup '+repr(e))
  q.close()
  (out/'native-samples.json').write_text(json.dumps(samples,indent=2)+'\n');(out/'heap-samples.json').write_text(json.dumps(heaps,indent=2)+'\n')
  (out/'native-report.json').write_text(json.dumps(dict(state_va=hex(state_va) if state_va else None,unique_exact_captures=len(frames),errors=errors,scope='Modified emulated application. Native loop owns pixels/bind/invalidate/swap. Host sends only START/STOP and reads QMP snapshots/captures.'),indent=2)+'\n')
  manifest=dict(roi=[36,54,444,186],frames=frames,telemetry='native-telemetry.jsonl',cleanup={d:dict(before=f'baseline-{d}.png',after=f'native-cleared-{d}.png') for d in ('hud','cluster')},requirements=dict(exact_unique_frames=32,duration_seconds=60,native_completed_hz=1,max_live_gpu_images=3),scenarios=[],execution=dict(launch='launch-receipt.json',qmp='qmp-commands.jsonl'))
  receipt=ctx['experiment']/'patch-application.json'
  manifest['original_files']=json.loads(receipt.read_text()).get('original_files',[])
  (out/'acceptance-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 assert not errors,errors
