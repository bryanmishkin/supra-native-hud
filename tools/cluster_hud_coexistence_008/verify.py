#!/usr/bin/env python3
"""Verify independent source updates, preserved factory pixels and full cleanup."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('trial',type=Path);p.add_argument('tach_inputs',type=Path)
p.add_argument('--compare',type=Path)
a=p.parse_args();d=a.trial
session=json.loads((d/'session.json').read_text())
stages={s['label']:s for s in session['stages']}
def rgb(label,display,root=d):return np.array(Image.open(root/f'{label}-{display}.png').convert('RGB'))
def difference(left,right):return int(np.any(left!=right,axis=2).sum())
checks={};data={}
def check(name,value):checks[name]=bool(value)
check('all_requests_accepted',all(t['return_code']==0 for t in session['transactions']))
check('cleanup_no_errors',not session['errors'])
for label in ('14-handoff-clear','99-final-clear'):
    for display in ('hud','cluster'):
        check(label+'-'+display,np.array_equal(rgb('00-baseline',display),rgb(label,display)))
check('cluster_changes_preserve_entire_hud',np.array_equal(rgb('02-combined-A','hud'),rgb('03-combined-B','hud')))
check('different_cluster_inputs_visible',difference(rgb('02-combined-A','cluster'),rgb('03-combined-B','cluster'))>1000)
check('tach_change_visible',difference(rgb('03-combined-B','hud'),rgb('04-tach-changed-video-B','hud'))>100)
check('tach_change_preserves_cluster_panel',np.array_equal(rgb('03-combined-B','cluster')[125:345,829:1243],rgb('04-tach-changed-video-B','cluster')[125:345,829:1243]))
excluded={'00-baseline','06-state-4','06-state-7','06-state-8','10-video-only-road-detached','14-handoff-clear','99-final-clear'}
match=[];factory=[]
for label,stage in stages.items():
    if label in excluded:continue
    source=(a.tach_inputs/f"perf-{stage['tach']['index']:03d}.bgra").read_bytes()
    expected=np.array(Image.frombytes('RGBA',(230,36),source,'raw','BGRA').convert('RGB'))
    count=difference(expected,rgb(label,'hud')[55:91,207:437]);match.append(dict(label=label,mismatches=count))
    for display,rect in [('hud',(207,55,437,91)),('cluster',(829,87,1243,345))]:
        base=rgb('00-baseline',display);active=rgb(label,display);mask=np.any(base!=active,axis=2)
        x0,y0,x1,y1=rect;mask[y0:y1,x0:x1]=False
        factory.append(dict(label=label,display=display,changed_pixels=int(mask.sum())))
check('all_active_hud_bitmaps_match_source',all(r['mismatches']==0 for r in match))
check('factory_pixels_outside_custom_regions_unchanged',all(r['changed_pixels']==0 for r in factory))
if '16-producer-stopped' in stages:
    held=difference(rgb('15-return-combined','cluster'),rgb('16-producer-stopped','cluster'))
    data['stopped_producer_cluster_changed_pixels']=held
    data['stopped_producer_hold_seconds']=8
    check('hud_updates_without_video_producer',difference(rgb('16-producer-stopped','hud'),rgb('17-tach-updates-with-producer-stopped','hud'))>100)
    check('producer_restart_preserves_hud',np.array_equal(rgb('17-tach-updates-with-producer-stopped','hud'),rgb('18-producer-resumed','hud')))
    dynamic=[]
    previous='18-producer-resumed'
    for i in range(12):
        video,tach=f'19-video-{i:02d}',f'20-tach-{i:02d}'
        dynamic.append(dict(index=i,hud_unchanged_by_video=np.array_equal(rgb(previous,'hud'),rgb(video,'hud')),
            panel_unchanged_by_tach=np.array_equal(rgb(video,'cluster')[125:345,829:1243],rgb(tach,'cluster')[125:345,829:1243]),
            video_changed=difference(rgb(previous,'cluster')[125:345,829:1243],rgb(video,'cluster')[125:345,829:1243])>1000,
            tach_changed=difference(rgb(video,'hud'),rgb(tach,'hud'))>0))
        previous=tach
    data['interleaved_updates']=dynamic
    check('all_interleaved_updates_independent',all(all(v for k,v in r.items() if k!='index') for r in dynamic))
if a.compare:
    common=[]
    other=json.loads((a.compare/'session.json').read_text())
    for stage in other['stages']:
        label=stage['label']
        if label not in stages:continue
        for display in ('hud','cluster'):
            common.append(dict(label=label,display=display,changed_pixels=difference(rgb(label,display),rgb(label,display,a.compare))))
    data['fresh_boot_comparisons']=common
    # Navigation states and detach-only probes are exploratory, not promised
    # deterministic transitions. Preserve every difference, and qualify only
    # the independently supplied content and full-withdrawal contract.
    required={'00-baseline','01-tach-only','02-combined-A','03-combined-B',
              '04-tach-changed-video-B','05-video-A-tach-held',
              '14-handoff-clear','15-return-combined','99-final-clear'}
    stable=[r for r in common if r['label'] in required]
    data['all_probe_frames_identical']=all(r['changed_pixels']==0 for r in common)
    data['exploratory_frame_differences']=[r for r in common if r['changed_pixels'] and r['label'] not in required]
    check('fresh_boot_reproduces_core_frames',len(stable)==2*len(required) and all(r['changed_pixels']==0 for r in stable))
result=dict(passed=all(checks.values()),checks=checks,source_matches=match,preserved_factory_pixels=factory,**data)
(d/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(passed=result['passed'],checks=checks,source_matches=len(match),**{k:v for k,v in data.items() if k not in ('interleaved_updates','fresh_boot_comparisons')}),indent=2))
raise SystemExit(0 if result['passed'] else 1)
