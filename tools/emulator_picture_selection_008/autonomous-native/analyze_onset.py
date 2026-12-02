"""Audit source-PNG timing and native visibility without relabeling stale captures.

A successful visibility check is sampled evidence, not a bound on unsampled
frames or proof of warning priority for every factory consumer.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from PIL import Image
from expected import decode_frame, expected_frame

def audit(scene):
    rows=[json.loads(x) for x in (scene/'warning-observations.jsonl').read_text().splitlines()]
    armed=json.loads((scene/'stimulus-armed.json').read_text())['index']
    start=next(i for i in range(armed+1,len(rows)) if rows[i]['requested']==1)
    end=next(i for i in range(start+1,len(rows)) if rows[i]['requested']==0)
    result=[]
    for i in range(max(armed,start-1),min(len(rows),end+2)):
        row=rows[i];path=scene/f'warning-{i:04d}-hud.png';blob=path.read_bytes();export=row['capture_exports']['hud']
        assert hashlib.sha256(blob).hexdigest()==export['sha256']
        crop=Image.open(path).convert('RGB').crop((36,54,444,186))
        frame=None
        try:
            f=decode_frame(crop)
            if crop.tobytes()==expected_frame(f).convert('RGB').tobytes():frame=f
        except ValueError:pass
        state=row.get('live_state',{})
        if state:
            raw=(scene/f'live-state-{i:04d}.bin').read_bytes()
            # Fields0..4 are the stable component prefix shared by N manifests.
            magic,version,widget,phase,frames=struct.unpack_from('<5I',raw)
            assert magic==0x33445548 and version==1
            assert (phase,frames)==(state['phase'],state['frames'])
            visibility=[(scene/f'custom-visible-{i:04d}-{n}.bin').read_bytes()[0] for n in range(2)]
            assert visibility==row['custom_node_visibility']
        result.append(dict(index=i,seconds=row['seconds'],requested=row['requested'],factory_visible=row['visible'],phase=state.get('phase'),native_frames=state.get('frames'),custom_nodes=row.get('custom_node_visibility'),exported_custom_frame=frame,png_export_relative_to_first_request_ms=(export['mtime_ns']-rows[start]['request_read_started_ns'])/1e6,png_predates_current_request_read=export['predates_request_sample']))
    active=[r for r in result if start<=r['index']<end]
    available=all(r['custom_nodes'] is not None for r in active)
    hidden=available and all(r['custom_nodes']==[0,0] and r['phase']==5 for r in active)
    stale=[r for r in active if r['exported_custom_frame'] is not None]
    return dict(native_visibility_sampling_available=available,all_sampled_active_custom_nodes_hidden=hidden,warning_start_index=start,warning_end_index=end,active_samples=len(active),custom_exports_during_warning=stale,samples=result,scope=__doc__,limits=['Request, node visibility and PNG are separate observations, not an atomic frame snapshot.','An older exported custom image is retained as a discrepancy; this audit does not retroactively fix any prior run.','Hidden nodes at sampled times do not prove an unsampled transition or all-warning priority.'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--scene',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.scene);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='samples'},indent=2))
