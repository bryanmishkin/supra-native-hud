#!/usr/bin/env python3
"""Independent comparison of saved automatic CC warning-yield experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from analyze import difference
from analyze_run import execution_record
from expected import decode_state, decode_frame, expected_frame, STATE_BYTES


def rgb(path):return np.asarray(Image.open(path).convert('RGB'))
def digest(array):return hashlib.sha256(array.tobytes()).hexdigest()
def load(scene):
    if not (scene/'warning-observer-report.json').exists() or not (scene/'combined-exit.json').exists():
        raise ValueError(f'Run completion markers missing: {scene}')
    return [json.loads(line) for line in (scene/'warning-observations.jsonl').read_text().splitlines() if line]
def active(row):return row['requested']==1 and row['visible']==1

def stable_indices(rows):
    return [i for i in range(1,len(rows)-1) if all(active(rows[j]) for j in (i-1,i,i+1))]

def states(scene,rows):
    result=[]
    for i,row in enumerate(rows):
        for candidate in row.get('custom_states',[]):
            data=(scene/f'discover-{i:04d}.bin').read_bytes()
            offset=int(candidate['address'],16)-0x1000000
            state=decode_state(data[offset:offset+STATE_BYTES])
            if state['widget']!=int(candidate['address'],16)-0x30:raise ValueError('State/widget mismatch')
            result.append(dict(index=i,seconds=row['seconds'],warning_active=active(row),phase=state['phase'],frames=state['frames'],requested=row['requested'],visible=row['visible']))
    return result

def compare_active(scene,rows,references):
    results=[]
    for i in stable_indices(rows):
        comparisons={}
        for display in ('hud','cluster'):
            actual=rgb(scene/f'warning-{i:04d}-{display}.png')
            fingerprint=digest(actual)
            comparisons[display]=dict(exact_factory_match=fingerprint in references[display])
            if fingerprint not in references[display]:
                comparisons[display]['nearest_factory_changed_pixels']=min(difference(actual,ref) for ref in references[display].values())
        results.append(dict(index=i,seconds=rows[i]['seconds'],comparisons=comparisons))
    return dict(verified=bool(results) and all(all(c['exact_factory_match'] for c in r['comparisons'].values()) for r in results),stable_active_samples=len(results),all_active_samples=sum(active(r) for r in rows),boundary_samples_excluded=sum(active(r) for r in rows)-len(results),mismatches=[r for r in results if not all(c['exact_factory_match'] for c in r['comparisons'].values())])

def audit(custom,control,negative):
    rows=load(custom);controls=load(control);neg=load(negative)
    references={d:{} for d in ('hud','cluster')}
    for i in stable_indices(controls):
        for d in references:
            image=rgb(control/f'warning-{i:04d}-{d}.png');references[d][digest(image)]=image
    if not all(references.values()):raise ValueError('Factory active reference missing')
    comparison=compare_active(custom,rows,references)
    negative_comparison=compare_active(negative,neg,references)
    observed=states(custom,rows)
    yielded=[r for r in observed if r['warning_active'] and r['phase']==5]
    active_state=[r for r in observed if r['warning_active']]
    pause=bool(yielded) and len(yielded)==len(active_state) and len({r['frames'] for r in yielded})==1
    after=[r for r in observed if yielded and r['index']>yielded[-1]['index'] and not r['warning_active'] and r['phase']==1]
    resumed=[]
    last_active=max(i for i,row in enumerate(rows) if active(row))
    for r in [dict(index=i) for i in range(last_active+1,len(rows))]:
        crop=Image.open(custom/f"warning-{r['index']:04d}-hud.png").convert('RGB').crop((36,54,444,186))
        try:
            frame=decode_frame(crop);count=difference(np.asarray(crop),np.asarray(expected_frame(frame).convert('RGB')))
            resumed.append(dict(index=r['index'],frame=frame,changed_pixels=count))
        except ValueError:resumed.append(dict(index=r['index'],decode_failed=True))
    first_exact=next((i for i,r in enumerate(resumed) if r.get('changed_pixels')==0),None)
    resume=first_exact is not None and all(r.get('changed_pixels')==0 for r in resumed[first_exact:]) and len(after)>1 and after[-1]['frames']>after[0]['frames']
    resume_transition=resumed[:first_exact] if first_exact is not None else resumed
    cleanup={d:difference(rgb(custom/f'baseline-{d}.png'),rgb(custom/f'warning-cleared-{d}.png')) for d in ('hud','cluster')}
    final_factory_comparison={d:difference(rgb(control/f'warning-cleared-{d}.png'),rgb(custom/f'warning-cleared-{d}.png')) for d in ('hud','cluster')}
    control_baseline_drift={d:difference(rgb(control/f'baseline-{d}.png'),rgb(control/f'warning-cleared-{d}.png')) for d in ('hud','cluster')}
    provenance={name:execution_record(scene,dict(launch='launch-receipt.json',qmp='qmp-commands.jsonl')) for name,scene in [('custom',custom),('control',control),('negative',negative)]}
    preexisting=bool(yielded) and any(r['phase']==1 and r['frames']>0 and r['index']<yielded[0]['index'] for r in observed)
    return dict(verified=comparison['verified'] and pause and resume and not any(cleanup.values()) and all(r['verified'] for r in provenance.values()),factory_warning_comparison=comparison,factory_reference_distinct_frames={k:len(v) for k,v in references.items()},paused_counter_verified=pause,yielded_state_samples=yielded,resume_verified=resume,resumed_captures=resumed,resume_transition_captures=resume_transition,interruption_of_prior_custom_rendering_observed=preexisting,cleanup_changed_pixels=cleanup,final_factory_comparison_changed_pixels=final_factory_comparison,control_baseline_drift_changed_pixels=control_baseline_drift,execution_observation_audit=provenance,negative_control_comparison=negative_comparison,custom_states=observed,limits=['Only this captured check-control slot4 warning interval is tested; no claim for all warnings or car deployment.','Stable active excludes only first/last neighboring boundary samples; mismatches inside the interval are retained.','Each stable screenshot must equal a complete factory-only screenshot on both displays.','Read-only state observations are sampled, not atomic with the screen capture.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--custom',type=Path,required=True);p.add_argument('--control',type=Path,required=True);p.add_argument('--negative',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.custom,a.control,a.negative);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('custom_states','resumed_captures','negative_control_comparison','yielded_state_samples')},indent=2));raise SystemExit(0 if r['verified'] else 2)
