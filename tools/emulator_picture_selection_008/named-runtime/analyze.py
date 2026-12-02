"""Report renderer, notification and transport outcomes without conflating them."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('experiment',type=Path);a=p.parse_args();scene=a.experiment/'scene'
r=json.loads((scene/'native-context.json').read_text());e=json.loads((scene/'external-updates.json').read_text()) if (scene/'external-updates.json').exists() else {'frames':[],'errors':[]};c=json.loads((scene/'combined-report.json').read_text())
cleanup={}
for d in ('hud','cluster'):
 before=Image.open(scene/f'baseline-{d}.png').convert('RGB');after=Image.open(scene/f'final-cleared-{d}.png').convert('RGB')
 cleanup[d]=ImageChops.difference(before,after).getbbox() is None
frames=r['cases'];external=e['frames']
result={'tested_route':r.get('tested_route'),'initial_custom_frame_proven':bool(frames and frames[0]['exact_rendered_pixels']),'native_context_cleanup':r['cleanup'],'native_package_count_restored':r.get('final_package_count')==r.get('initial_package_count'),'native_context_frames':len(frames),'native_render_matches':[f['exact_rendered_pixels'] for f in frames],'retained_same_wrapper':all(f['scene_wrapper']==f['retained_wrapper'] for f in frames),'automatic_refresh_all_frames_match':len(frames)==8 and all(f['exact_rendered_pixels'] for f in frames),'external_accepted_frames':sum(f['upload_accepted'] for f in external),'external_testbmp_matches':[f['testbmp_matches_uploaded_pixels'] for f in external if f['testbmp_matches_uploaded_pixels'] is not None],'external_testbmp_unchanged':[f['testbmp_crop_unchanged'] for f in external if f['testbmp_crop_unchanged'] is not None],'display_cleanup_exact':cleanup,'errors':c['errors']+e['errors'],'scope':'Native registration used host-supplied package memory and directed calls; only the separate wire phase tests external resource delivery. No externally admitted named-package path is established by internal registration.'}
result['pending_queue_restored']=r.get('pending_queue_restored')
result['directed_queue_dispatch']=r.get('directed_queue_dispatch',False)
result['directed_requeue_positive_control']=r.get('directed_requeue_positive_control',False)
if result['directed_requeue_positive_control'] and result['pending_queue_restored'] is None:
 result['native_context_cleanup']=None # earlier run did not verify pending-queue ownership
result['continuous_render_all_frames_match']=result['automatic_refresh_all_frames_match']
if result['directed_requeue_positive_control']:
 result['automatic_refresh_all_frames_match']=False
result['package_lookup_matches']=[x['matches_replacement'] for x in r.get('package_lookups',[])]
result['application_reload_notification']=r.get('application_reload_notification')
result['automatic_refresh_test_admissible']=bool(not result['directed_requeue_positive_control'] and frames and frames[0]['exact_rendered_pixels'] and all(f['scene_wrapper']==f['retained_wrapper'] for f in frames))
observations=r.get('native_bind_observations',[])
branches=[]
for enter,branch in zip(observations[::2],observations[1::2]):
 assert enter['pc']=='0x365b48' and branch['pc']=='0x365b5c'
 active=int(enter['active_graphics_resource'],16)!=0
 zero_flag=bool(int(branch['cpsr'],16)&(1<<30))
 branches.append({'active_graphics_resource':active,'conditional_return_taken':not zero_flag,'return_zero':int(branch['r0'],16)==0})
result['native_bind_guard_observations']=branches
result['active_resource_rejections']=sum(x['active_graphics_resource'] and x['conditional_return_taken'] and x['return_zero'] for x in branches)
(scene/'assessment.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
