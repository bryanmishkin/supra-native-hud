#!/usr/bin/env python3
"""Independently inspect saved native fault-cycle memory and scene evidence."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image
from expected import decode_state, decode_frame, expected_frame
from heap_stats import heap_stats, snapshot_reader
from analyze_run import execution_record, METRICS
from analyze import difference


def inspect(scene):
    report=json.loads((scene/'fault-recovery.json').read_text())
    baseline=heap_stats(snapshot_reader((scene/'baseline-heap.bin').read_bytes(),0x1000000))
    def diff(label,display):
        a=np.asarray(Image.open(scene/f'baseline-{display}.png').convert('RGB'))
        b=np.asarray(Image.open(scene/f'{label}-{display}.png').convert('RGB'))
        return difference(a,b)
    cycles=[]
    for c in report['cycles']:
        number=c['cycle'];prefix=f'fault-{number}'
        prior=decode_state((scene/f'{prefix}-before-state.bin').read_bytes())
        stopped=decode_state((scene/f'{prefix}-stopped-state.bin').read_bytes())
        states=[decode_state(p.read_bytes()) for p in sorted(scene.glob(f'{prefix}-[0-9][0-9][0-9]-state.bin'))]
        terminal=[s for s in states if s['starts']>prior['starts'] and s['phase']==3 and s['error']==12 and s['frames']==24]
        frame_records=[]
        for p in sorted(scene.glob(f'{prefix}-[0-9][0-9][0-9]-hud.png')):
            s=decode_state(p.with_name(p.name.replace('-hud.png','-state.bin')).read_bytes())
            im=Image.open(p).convert('RGB').crop((36,54,444,186))
            row=dict(file=p.name,phase=s['phase'],exact=False)
            try:
                frame=decode_frame(im);changed=difference(np.asarray(im),np.asarray(expected_frame(frame).convert('RGB')))
                row.update(frame=frame,changed_pixels=changed,exact=changed==0)
            except ValueError as e:row['decode_error']=str(e)
            frame_records.append(row)
        auto=c.get('automatic_clear') or {}
        auto_diffs={d:diff(auto['label'],d) for d in ('hud','cluster')} if auto else None
        stopped_diffs={d:diff(prefix+'-cleared',d) for d in ('hud','cluster')}
        heap=heap_stats(snapshot_reader((scene/f'{prefix}-cleared-heap.bin').read_bytes(),0x1000000))
        delta={k:heap[k]-baseline[k] for k in METRICS}
        zero_fields=('owned_bytes','live_gpu_images','private_owners','held_original','held_b','held_c','owner_original','owner_b','owner_c')
        terminal_clean=bool(terminal) and all(all(s[k]==0 for k in zero_fields) and s['allocations']==s['frees'] for s in terminal)
        stop_clean=all(stopped[k]==0 for k in zero_fields) and stopped['allocations']==stopped['frees']
        exacts=[r for r in frame_records if r['exact']]
        verified=terminal_clean and stop_clean and bool(exacts) and auto_diffs is not None and not any(auto_diffs.values()) and not any(stopped_diffs.values()) and not any(delta.values()) and stopped['starts']>prior['starts']
        cycles.append(dict(cycle=number,verified=verified,prior_starts=prior['starts'],stopped_starts=stopped['starts'],terminal_fault_clean=terminal_clean,stopped_owners_zero=stop_clean,exact_capture_count=len(exacts),distinct_exact_frames=sorted({r['frame'] for r in exacts}),captures=frame_records,automatic_clear_changed_pixels=auto_diffs,automatic_clear_before_stop_reported=auto.get('before_external_stop'),reported_seconds_after_fault_observation=auto.get('seconds_after_fault_observation'),stop_clear_changed_pixels=stopped_diffs,heap_in_use_bytes=heap['in_use_bytes'],heap_final_minus_baseline=delta))
    execution=execution_record(scene,dict(launch='launch-receipt.json',qmp='qmp-commands.jsonl'))
    final={d:diff('fault-final-cleared',d) for d in ('hud','cluster')}
    progression=len(cycles)==2 and cycles[1]['prior_starts']==cycles[0]['stopped_starts'] and cycles[1]['stopped_starts']>cycles[0]['stopped_starts']
    return dict(verified=len(cycles)==2 and all(c['verified'] for c in cycles) and progression and execution['verified'] and not any(final.values()) and not report['errors'],cycles=cycles,restart_progression_verified=progression,baseline_heap=baseline,final_clear_changed_pixels=final,execution_observation_audit=execution,errors=report['errors'],limits=['Injected application error12 before frame24 mutation only; not arbitrary hardware/GPU/allocator failure coverage.','Automatic clear images and terminal state independently verified; before-STOP ordering and delay come from runner control flow/report, not an independent optical timing instrument.','HMI heap snapshots exclude GPU device pools and other heaps.'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('scene',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=inspect(a.scene);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(verified=r['verified'],cycles=[{k:v for k,v in c.items() if k!='captures'} for c in r['cycles']],restart_progression_verified=r['restart_progression_verified'],execution=r['execution_observation_audit']),indent=2));raise SystemExit(0 if r['verified'] else 2)
