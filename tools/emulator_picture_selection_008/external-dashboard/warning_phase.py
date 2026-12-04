"""Captured refuel handoff, including the exact first returning generation."""
import hashlib,json,struct,threading,time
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
 before=state('warning-before');previous_count=before['mailbox']['warning_resume_count']
 errors=[];observations=[];start=time.monotonic();active=[];stable=[];first_request_ns=None;resume_row=None
 stop=threading.Event();active_seen=threading.Event()
 (out/'stimulus-armed.json').write_text(json.dumps({'monotonic':start,'reason':'External output established; replay only the pinned refuel control'}))
 def send():
  try:
   for i in range(80):
    if stop.is_set():break
    # After onset, alternate two images different from the pre-warning image.
    # On the first native return observation, stop publishing so that its
    # generation remains stable until the asynchronous PNG export is verified.
    upload((13 if i%2 else 19) if active_seen.is_set() else i%24,0x01000008+(i%2))
    if stop.wait(.55):break
  except BaseException as e:errors.append(repr(e))
 sender=threading.Thread(target=send);sender.start();i=0
 try:
  while time.monotonic()-start<40:
   before_ns=time.time_ns();s=state(f'warning-{i:03d}');st=s['state'];cap=capture(f'warning-{i:03d}')
   blocked=st['cc_hud_requested']!=0 or st['cc_hud_visible']!=0
   row=dict(index=i,seconds=time.monotonic()-start,state=s,capture=cap,blocked=blocked,read_started_ns=before_ns)
   if blocked:
    active_seen.set()
    if first_request_ns is None:first_request_ns=before_ns
    nodes=struct.unpack('<II',q.read(PHYSICAL_BIAS+state_va-0x30+0x28,8,out/f'warning-{i:03d}-nodes.bin'))
    row['custom_visibility']=[q.read(PHYSICAL_BIAS+n+0x36,1,out/f'warning-{i:03d}-node-{k}.bin')[0] for k,n in enumerate(nodes)]
    active.append(row)
    if cap['exports']['hud']['mtime_ns']>first_request_ns+300000000 and st['cc_hud_requested']==1 and st['cc_hud_visible']==1:
     row['factory_control_matches']={d:hashlib.sha256(Image.open(out/f'warning-{i:03d}-{d}.png').convert('RGB').tobytes()).hexdigest() in refs[d] for d in refs}
     stable.append(row)
   observations.append(row)
   if s['mailbox']['warning_resume_count']>previous_count:
    resume_row=row;stop.set();break
   i+=1;time.sleep(.12)
 finally:
  stop.set();sender.join(10)
  (out/'warning-observations.json').write_text(json.dumps(observations,indent=2)+'\n')
 assert not sender.is_alive() and not errors,errors
 assert active and resume_row,'No observed first native warning return'
 settled=state('warning-return-stable');mb=settled['mailbox'];generation=mb['warning_resume_generation'];old=mb['warning_resume_previous']
 uploads=[r for r in v['records'] if r['method']==3]
 assert mb['accepted']==mb['generation']==len(uploads) and mb['busy']==mb['rejected']==0
 assert [r['expected_generation'] for r in uploads]==list(range(1,len(uploads)+1))
 by_generation={r['expected_generation']:r for r in uploads};source=by_generation[generation];prior=by_generation[old]
 assert generation==mb['generation']==settled['state']['displayed_frame'],'A later upload raced the first-return observation'
 assert generation>old and source['rgba_sha256']!=prior['rgba_sha256']
 exact=None;return_samples=[]
 for j in range(10):
  s=state(f'warning-return-{j:02d}');cap=capture(f'warning-return-{j:02d}')
  row={'state':s,'capture':cap};return_samples.append(row)
  assert s['mailbox']['generation']==generation and s['state']['displayed_frame']==generation
  if cap['frame']==source['frame'] and cap['exports']['hud']['mtime_ns']>active[-1]['read_started_ns']:
   assert s['state']['phase']==1
   exact=row;break
  time.sleep(.1)
 report=dict(scope=__doc__,sender_errors=errors,active_samples=len(active),stable_samples=len(stable),
  native_nodes_hidden=all(r['custom_visibility']==[0,0] and r['state']['state']['phase']==5 for r in active),
  renderer_paused=len({r['state']['state']['frames'] for r in active})==1,
  uploads_continued=active[-1]['state']['mailbox']['accepted']>active[0]['state']['mailbox']['accepted'],
  stable_factory_displays_exact=bool(stable) and all(all(r['factory_control_matches'].values()) for r in stable),
  resumed=bool(exact),first_return=dict(generation=generation,previous_displayed_generation=old,
   source=source,previous_source=prior,first_native_observation=resume_row,stable_pixel_observation=exact,
   generation_frozen_after_first_return=True,displayed_pixels_differ_from_pre_warning=True),
  return_samples=return_samples,control=str(control),observations=observations,
  limits=['Captured refuel control only; not every alert or physical timing.','Sender pauses after native first-return detection to correlate that exact generation with delayed PNG output.','QMP/PNG samples are not atomic; generation stability and real export timestamps are checked explicitly.'])
 (out/'external-warning.json').write_text(json.dumps(report,indent=2)+'\n')
 assert all(report[k] for k in ('native_nodes_hidden','renderer_paused','uploads_continued','stable_factory_displays_exact','resumed')), {k:v for k,v in report.items() if k not in ('observations','first_return','return_samples')}
 return report
