"""Correlate frozen per-frame source snapshots with selection ACKs, never scanout."""
import argparse,json,math
from pathlib import Path

def unique(items):
    result={}
    for k,v in items:
        if k in result:raise ValueError('Duplicate JSON key')
        result[k]=v
    return result

def analyze(path):
    raw=path.read_bytes();lines=raw.splitlines();partial=bool(raw and not raw.endswith(b'\n'))
    if partial:lines=lines[:-1]
    frames={};seen=set();values={};unchanged=0;initial=0
    for line in lines:
        row=json.loads(line,object_pairs_hook=unique)
        if 'metric_frame' in row:
            id=row['metric_frame']
            if id in frames:raise ValueError('Duplicate frame snapshot')
            if len(row['sources'])!=5 or [x['slot'] for x in row['sources']]!=list(range(5)):raise ValueError('Invalid slots')
            frames[id]=row
        if 'metric_outcome' in row:
            id=row['metric_outcome']
            if id not in frames or id in seen:raise ValueError('Missing/duplicate frame correlation')
            seen.add(id);f=frames[id]
            if row['at_ms']<f['render_ms']:raise ValueError('Reversed render/ACK clock')
            if row['stage']=='unchanged_not_uploaded':unchanged+=1;continue
            if row['stage']=='setup_ack':initial+=1;continue
            if row['stage']!='selection_ack':raise ValueError('Unknown outcome')
            for s in f['sources']:
                if not s['valid']:continue
                if not 0<=s['source_ms']<=f['render_ms']:raise ValueError('Invalid source timestamp')
                key=f"{s['metric']}:{s['clock_origin']}"
                values.setdefault(key,[]).append(row['at_ms']-s['source_ms'])
    def stats(xs):
        ys=sorted(xs);return dict(count=len(ys),p50_ms=ys[(len(ys)-1)//2],p95_ms=ys[math.ceil(len(ys)*.95)-1],max_ms=ys[-1])
    return dict(boundary='local receipt/request start to receiver selection ACK; not ECU acquisition or visible scanout',
        metrics={k:stats(v) for k,v in values.items()},unchanged_not_uploaded=unchanged,setup_acks_excluded=initial,
        unfinished_frames=len(set(frames)-seen),partial_trailing_line_excluded=partial)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('journal',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with a.output.open('x') as out:json.dump(analyze(a.journal),out,indent=2);out.write('\n')
