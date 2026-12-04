"""Reuse the established captured refuel/CheckControl input in emulator only."""
import hashlib,json,os,struct,threading,time
from pathlib import Path
from PIL import Image
from heap_stats import PHYSICAL_BIAS

def exercise(v):
 out,root,q,state,capture,upload,state_va=(v[k] for k in ('out','root','q','state','capture','upload','state_va'))
 control=root/'outputs/v3-onset-timed-factory-2026-12-02/scene'
 rows=[json.loads(s) for s in (control/'warning-observations.jsonl').read_text().splitlines()]
 refs={d:set() for d in ('hud','cluster')}
 for i in range(1,len(rows)-1):
  if all(rows[j]['requested']==1 and rows[j]['visible']==1 for j in (i-1,i,i+1)):
   for d in refs:refs[d].add(hashlib.sha256(Image.open(control/f'warning-{i:04d}-{d}.png').convert('RGB').tobytes()).hexdigest())
 assert all(refs.values())
 errors=[];observations=[];start=time.monotonic();active=[];stable=[];first_request_ns=None
 (out/'stimulus-armed.json').write_text(json.dumps({'monotonic':start,'reason':'External custom output already established; replay only the retained refuel control'}))
 def send():
  try:
   for i in range(65):upload(i%24,0x01000008+(i%2));time.sleep(.55)
  except BaseException as e:errors.append(repr(e))
 sender=threading.Thread(target=send);sender.start();i=0
 while sender.is_alive() or time.monotonic()-start<37:
  before_ns=time.time_ns();s=state(f'warning-{i:03d}');st=s['state'];cap=capture(f'warning-{i:03d}')
  blocked=st['cc_hud_requested']!=0 or st['cc_hud_visible']!=0
  row=dict(index=i,seconds=time.monotonic()-start,state=s,capture=cap,blocked=blocked,read_started_ns=before_ns)
  if blocked:
   if first_request_ns is None:first_request_ns=before_ns
   nodes=struct.unpack('<II',q.read(PHYSICAL_BIAS+state_va-0x30+0x28,8,out/f'warning-{i:03d}-nodes.bin'))
   row['custom_visibility']=[q.read(PHYSICAL_BIAS+n+0x36,1,out/f'warning-{i:03d}-node-{k}.bin')[0] for k,n in enumerate(nodes)]
   active.append(row)
   # Old PNGs remain classified by their real export times, never relabeled.
   if cap['exports']['hud']['mtime_ns']>first_request_ns+300000000 and st['cc_hud_requested']==1 and st['cc_hud_visible']==1:
    row['factory_control_matches']={d:hashlib.sha256(Image.open(out/f'warning-{i:03d}-{d}.png').convert('RGB').tobytes()).hexdigest() in refs[d] for d in refs}
    stable.append(row)
  observations.append(row);i+=1;time.sleep(.14)
 sender.join(10);assert not sender.is_alive()
 last=state('warning-end');capture('warning-end')
 report=dict(scope=__doc__,sender_errors=errors,active_samples=len(active),stable_samples=len(stable),
  native_nodes_hidden=bool(active) and all(r['custom_visibility']==[0,0] and r['state']['state']['phase']==5 for r in active),
  renderer_paused=bool(active) and len({r['state']['state']['frames'] for r in active})==1,
  uploads_continued=bool(active) and active[-1]['state']['mailbox']['accepted']>active[0]['state']['mailbox']['accepted'],
  stable_factory_displays_exact=bool(stable) and all(all(r['factory_control_matches'].values()) for r in stable),
  resumed=bool(active) and last['state']['phase']==1 and last['state']['frames']>active[-1]['state']['state']['frames'],
  control=str(control),observations=observations,
  limits=['Captured refuel/CheckControl stimulus only, not every factory alert or vehicle acceptance.','Native nodes and exported PNGs are sampled separately; stale exports remain explicit.'])
 (out/'external-warning.json').write_text(json.dumps(report,indent=2)+'\n')
 assert not errors and all(report[k] for k in ('native_nodes_hidden','renderer_paused','uploads_continued','stable_factory_displays_exact','resumed')), {k:v for k,v in report.items() if k!='observations'}
 return report
