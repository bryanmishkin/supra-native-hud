#!/usr/bin/env python3
"""Saved paired-emulator evidence for running-custom → warning → custom → STOP."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
from analyze import difference
from analyze_run import execution_record
from analyze_warning import load,active,stable_indices,states,rgb,digest
from analyze_proxy import audit as proxy_audit
from expected import decode_state,decode_frame,expected_frame,STATE_BYTES


def custom_capture(scene,index):
    crop=Image.open(scene/f'warning-{index:04d}-hud.png').convert('RGB').crop((36,54,444,186))
    try:
        frame=decode_frame(crop);changed=difference(np.asarray(crop),np.asarray(expected_frame(frame).convert('RGB')))
        return dict(index=index,frame=frame,changed_pixels=changed,exact=changed==0)
    except ValueError as e:return dict(index=index,exact=False,error=str(e))

def audit(custom_run,control_run):
    custom,control=custom_run/'scene',control_run/'scene'
    rows,controls=load(custom),load(control);observed=states(custom,rows)
    armed=json.loads((custom/'stimulus-armed.json').read_text());arm=armed['index']
    cache_audits={}
    for name,scene,samples in [('custom',custom,rows),('factory',control,controls)]:
        transitions=[];previous=None;consistent=True
        for i,row in enumerate(samples):
            raw=(scene/f'cc-flags-{i:04d}.bin').read_bytes()
            if len(raw)<0x48f:continue
            values=dict(cc_active=raw[0],cc_alternate=raw[0x85],cc_message_id=int.from_bytes(raw[0x12f:0x131],'little'),cc_message_mode=raw[0x12f+62],cc_message_flag=raw[0x12f+63],cc_id_cache=int.from_bytes(raw[0x48d:0x48f],'little'))
            consistent=consistent and all(row.get(k)==v for k,v in values.items())
            if values!=previous:transitions.append(dict(index=i,seconds=row['seconds'],**values));previous=values
        cache_audits[name]=dict(raw_snapshot_row_consistency=consistent,transitions=transitions,expanded_snapshot_available=bool(transitions))
    admission=[r for r in observed if r['index']<=arm][-3:]
    admission_captures=[custom_capture(custom,r['index']) for r in admission]
    admission_ok=len(admission)==3 and all(r['phase']==1 and r['frames']>=150 and not r['warning_active'] for r in admission) and all(r['exact'] for r in admission_captures)
    selected=[i for i in stable_indices(rows) if i>arm]
    refs={d:{} for d in ('hud','cluster')}
    for i in stable_indices(controls):
        for d in refs:
            a=rgb(control/f'warning-{i:04d}-{d}.png');refs[d][digest(a)]=a
    checks=[]
    for i in selected:
        check=dict(index=i,seconds=rows[i]['seconds'],displays={})
        for d in refs:
            a=rgb(custom/f'warning-{i:04d}-{d}.png');h=digest(a)
            check['displays'][d]=dict(exact=h in refs[d],nearest_changed_pixels=0 if h in refs[d] else min(difference(a,b) for b in refs[d].values()))
        checks.append(check)
    matching=bool(checks) and all(all(v['exact'] for v in r['displays'].values()) for r in checks)
    yielded=[r for r in observed if r['index']>arm and r['warning_active']]
    paused=bool(yielded) and all(r['phase']==5 for r in yielded) and len({r['frames'] for r in yielded})==1
    after_last=max([i for i in range(arm+1,len(rows)) if active(rows[i])],default=len(rows))
    resumed=[custom_capture(custom,i) for i in range(after_last+1,len(rows))]
    first_exact=next((i for i,r in enumerate(resumed) if r['exact']),None)
    resumed_states=[r for r in observed if r['index']>after_last and r['phase']==1]
    resume=first_exact is not None and all(r['exact'] for r in resumed[first_exact:]) and len(resumed_states)>=2 and resumed_states[-1]['frames']>resumed_states[0]['frames']
    final_pixels={d:difference(rgb(custom/f'warning-cleared-{d}.png'),rgb(control/f'warning-cleared-{d}.png')) for d in ('hud','cluster')}
    candidates=[c for row in rows for c in row.get('custom_states',[])];address=int(candidates[-1]['address'],16)
    heap=(custom/'warning-cleared-heap.bin').read_bytes();offset=address-0x1000000;stopped=decode_state(heap[offset:offset+STATE_BYTES])
    zero=('owned_bytes','live_gpu_images','private_owners','owner_original','owner_b','owner_c','held_original','held_b','held_c')
    owned_clean=stopped['phase']==0 and all(stopped[k]==0 for k in zero) and stopped['allocations']==stopped['frees']
    streams={name:proxy_audit(run) for name,run in [('custom',custom_run),('factory',control_run)]}
    execution={name:execution_record(scene,dict(launch='launch-receipt.json',qmp='qmp-commands.jsonl')) for name,scene in [('custom',custom),('factory',control)]}
    return dict(verified=admission_ok and matching and paused and resume and not any(final_pixels.values()) and owned_clean and all(r['verified'] for r in streams.values()) and all(r['verified'] for r in execution.values()),prewarning_admission_verified=admission_ok,arming_receipt=armed,prewarning_native_states=admission,prewarning_actual_captures=admission_captures,stable_new_warning_comparison_verified=matching,stable_new_warning_samples=len(checks),warning_mismatches=[r for r in checks if not all(v['exact'] for v in r['displays'].values())],paused_counter_verified=paused,yielded_states=yielded,resume_verified=resume,resumed_captures=resumed,resume_transition_captures=resumed[:first_exact] if first_exact is not None else resumed,final_factory_comparison_changed_pixels=final_pixels,stopped_ownership_verified=owned_clean,stopped_state=stopped,stream_audits=streams,native_cache_audits=cache_audits,execution_observation_audits=execution,limits=['Captured CC descriptor replay over isolated emulated SPI, not a head-unit external admission interface.','Coverage is this observed warning after custom rendering, not every warning/navigation input or car deployment.','Stable warning comparison excludes immediate neighboring onset/withdrawal boundary samples; retained resume transition frames remain explicit.','Missing proxy completion receipt is reported; actual saved input/output bytes are independently checked instead.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--custom',type=Path,required=True);p.add_argument('--control',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.custom.resolve(),a.control.resolve());a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('resumed_captures','stopped_state','stream_audits','yielded_states')},indent=2));raise SystemExit(0 if r['verified'] else 2)
