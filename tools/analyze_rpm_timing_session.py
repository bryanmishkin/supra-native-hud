#!/usr/bin/env python3
"""Analyze retained worker journals; no connection, source-age or scanout inference."""
import argparse,hashlib,json,math,statistics
from pathlib import Path

def stats(v):
    v=sorted(v)
    return dict(count=len(v),minimum=v[0],median=statistics.median(v),p95=v[math.ceil(.95*len(v))-1],maximum=v[-1]) if v else None
def analyze(raw):
    malformed=[];selected=[];rpm=[];partial=bool(raw and not raw.endswith(b'\n'))
    lines=raw.splitlines()
    for n,line in enumerate(lines,1):
        if partial and n==len(lines):continue
        try:r=json.loads(line)
        except (ValueError,UnicodeDecodeError):malformed.append(n);continue
        if not isinstance(r,dict):malformed.append(n);continue
        if r.get('frame_selected'):
            a,b=r.get('sample_ms'),r.get('ack_ms')
            if type(a)!=int or type(b)!=int or a<0 or b<a:raise ValueError('Invalid timestamp at line '+str(n))
            if 'source_to_ack_ms' in r and r['source_to_ack_ms']!=b-a:raise ValueError('Duration mismatch at line '+str(n))
            selected.append((a,b))
        if all(k in r for k in ('rpm','sample_ms','frame')):
            if type(r['sample_ms'])!=int or type(r['frame'])!=int:raise ValueError('Invalid sample record')
            rpm.append(r)
    times=[]
    for r in rpm:
        t=r['sample_ms']
        if times and t<times[-1]:raise ValueError('Source receipt clock reversed')
        if not times or times[-1]!=t:times.append(t)
    lag=[b-a for a,b in selected];gaps=[b-a for a,b in zip(times,times[1:])]
    return dict(sha256=hashlib.sha256(raw).hexdigest(),receipt_to_selection_ack_ms=stats(lag),consumed_receipt_gaps_ms=stats(gaps),
                over_50ms=sum(x>50 for x in lag),malformed_complete_lines=malformed,incomplete_final_line=partial,
                complete_startup_coverage_proven=False,engine_source_age_known=False,physical_latency_known=False,
                caveat='Consumed samples only; gaps may skip callbacks. ACK excludes scanout. A bounded/rotated journal is a window, not proof of complete source history.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('journal',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    report=analyze(a.journal.read_bytes())
    with a.out.open('x') as f:f.write(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
