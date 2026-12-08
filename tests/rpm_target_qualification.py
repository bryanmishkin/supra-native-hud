"""Serial, segmented source-age / display-delay qualification. Offline only.

Functional assertions must pass in every case. Timing verdicts are measured,
not assumed: deliberately cached/slow controls are expected to miss the target.
Runs are segmented to preserve the existing bounded production journal.
"""
import argparse,json
from pathlib import Path
from rpm_refresh_benchmark import run,stats

CASES=[('steady','steady',0,0,3,4),('flash','flash',0,0,3,4),
       ('delay-2','flash',0,2,3,2),('delay-5','flash',0,5,3,1),
       ('cache-10','flash',10,0,3,2),('cache-20','flash',20,0,3,2),
       ('cache-100','flash',100,0,3,1),('slow-service','flash',0,0,35,1)]

def summarize(out):
    results=[]
    for name,mode,cache,delay,service,repeats in CASES:
        rows=json.loads((out/name/'summary.json').read_text());assert len(rows)==repeats
        windows=[];frames=[]
        for raw in sorted((out/name).glob('*/raw')):
            windows+=json.loads((raw/'crossings.json').read_text())
            frames+=json.loads((raw/'correlated.json').read_text())
        latency=stats([w['latency_ms'] for w in windows if not w['missed']])
        missed=sum(w['missed'] for w in windows);first_off=sum(not w['first_frame_on'] for w in windows)
        results.append(dict(case=name,mode=mode,source_cache_ms=cache,service_ms=service,peer_processing_delay_per_rpc_ms=delay,
                            segments=repeats,seconds_per_segment=8,complete_on_windows=len(windows),missed=missed,first_frame_off=first_off,
                            source_crossing_to_peer_selection_observation_ms=latency,
                            receipt_to_peer_selection_observation_ms=stats([f['at_ms']-f['sample_ms'] for f in frames]),
                            source_age_at_peer_selection_observation_ms=stats([f['at_ms']-f['source_ms'] for f in frames]),
                            matched_rpm_regions=len(frames),all_cleanup_verified=all(r['cleanup'] for r in rows),
                            target_met=bool(latency and not missed and not first_off and latency['p95']<=25 and latency['max']<=50)))
    report=dict(scope='Host production feed/worker; known modeled source clock; loopback peer selection observation after explicit per-RPC processing delay; excludes native/physical scanout',
                target=dict(p95_ms=25,maximum_ms=50),percentile='nearest rank',cases=results,
                note='Older per-segment field names say selection_request; at_ms includes the disclosed modeled peer processing delay. This aggregate names the actual boundary.',
                physical_target_met=False)
    (out/'qualification.json').write_text(json.dumps(report,indent=2)+'\n');return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('workers','profile','reference','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--analyze-only',action='store_true');a=p.parse_args()
    if not a.analyze_only:
        a.out.mkdir(parents=True,exist_ok=False)
        for name,mode,cache,delay,service,repeats in CASES:
            run(argparse.Namespace(out=a.out/name,reference=a.reference,workers=a.workers,profile=a.profile,
                modes=None,controls=False,source_period_ms=cache,service_ms=service,repeats=repeats,
                intervals=[5],duration=8,shift_mode=mode,processing_delay_ms=delay))
    print(json.dumps(summarize(a.out)))
