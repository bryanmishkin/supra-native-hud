"""Separate stock consumer-swap evidence from missing full-area custom admission."""
import argparse,json,hashlib
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('experiment',type=Path);a=p.parse_args();s=a.experiment/'scene'
r=json.loads((s/'stock-swap-observations.json').read_text());guidance=(s/'graphical-report.json').exists();e=json.loads((s/('graphical-report.json' if guidance else 'external-updates.json')).read_text());c=json.loads((s/'combined-report.json').read_text())
def im(name):return Image.open(s/name).convert('RGB')
def equal(a,b):return ImageChops.difference(a,b).getbbox() is None
baseline={d:im('baseline-'+d+'.png') for d in ('hud','cluster')};cleanup={d:equal(baseline[d],im(('final-cleared-' if (s/'final-cleared-hud.png').exists() else 'failure-cleared-')+d+'.png')) for d in baseline}
refs={};cases=[]
for x in r['cases']:
 phase='factory-%02d'%x['index'];frame=im(phase+'-hud.png');selector=x['selector'];refs.setdefault(selector,frame)
 events=[v for v in r['events'] if v['phase']==phase]
 cases.append(dict(index=x['index'],selector=selector,matches_selector_control=equal(frame,refs[selector]),lookups=[v['name'] for v in events if v['kind']=='factory_lookup'],binds=[v for v in events if v['kind']=='bind'],assignments=[v for v in events if v['kind']=='consumer_assigned']))
binds=[v for v in r['events'] if v['kind']=='bind'];releases=[v for v in r['events'] if v['kind']=='gpu_release_return'];creates=[v for v in r['events'] if v['kind']=='gpu_created']
result={'scope':r['scope'],'factory_cases':cases,'factory_controls_differ':len(refs)==2 and not equal(*refs.values()),'all_factory_frames_match':len(cases)==12 and all(x['matches_selector_control'] for x in cases),'native_bind_counts':{consumer:sum(x['consumer']==consumer for x in binds) for consumer in ('TestBmp','list','guidance')},'all_observed_binds_use_inactive_wrapper':bool(binds) and all(int(v['gpu'],16)==0 for v in binds),'gpu_creation_count':len(creates),'gpu_release_return_count':len(releases),'observed_releases_clear_handle':bool(releases) and all(int(v['gpu'],16)==0 and v['result']==1 for v in releases),'external_uploads':len(e['cases']) if guidance else sum(v['upload_accepted'] for v in e['frames']),'full_area_custom_frames':0 if guidance else sum(bool(v['testbmp_matches_uploaded_pixels']) for v in e['frames']),'display_cleanup_exact':cleanup,'errors':r['observer_errors']+e.get('errors',e.get('cleanup_errors',[]))+c['errors'],'external_full_area_custom_binding_proven':False}
result['distinct_uploaded_pixel_hashes']=len({x['pixel_sha256'] for x in e['cases']}) if guidance else len({x['source_sha256'] for x in e['frames']})
result['dynamic_unique_pixels']=e.get('dynamic_unique_pixels',False)
result['external_frame_pixel_hashes']=[hashlib.sha256(im(x.name).tobytes()).hexdigest() for x in sorted(s.glob('graphical-v2-*-hud.png'))] if guidance else [hashlib.sha256(im('external-%02d-hud.png'%x['frame']).tobytes()).hexdigest() for x in e['frames']]
result['distinct_external_display_frames']=len(set(result['external_frame_pixel_hashes']))
result['replacement_phase_distinct_frames']=len(set(result['external_frame_pixel_hashes'][:4]))
result['delete_recreate_phase_distinct_frames']=len(set(result['external_frame_pixel_hashes'][4:]))
if guidance:
 result['scope']='Stock external Guidance updates and factory full-area selectors; debugger observation only. Separate consumers; no full-area custom binding inferred.'
 proof=[]
 for frame in sorted(s.glob('graphical-v2-*-hud.png')):
  index=int(frame.name.split('-')[2])
  expected=Image.frombytes('RGBA',(230,36),(s/f'perf-{index:03d}.bgra').read_bytes(),'raw','BGRA').convert('RGB')
  proof.append({'frame':index,'exact':equal(im(frame.name).crop((207,55,437,91)),expected)})
 result['captured_guidance_pixels']=proof
 result['all_captured_guidance_pixels_exact']=len(proof)==11 and all(x['exact'] for x in proof)
(s/'assessment.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='factory_cases'},indent=2))
