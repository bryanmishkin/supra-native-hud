"""Production feed/worker timing with a modeled DSI service and loopback RIC.
No car, native MOST service or physical receiver is contacted. The source clock,
cache and serial service latency are fixture assumptions, never measured ECU rates.
"""
import argparse, hashlib, json, math, os, resource, statistics, subprocess, time
from pathlib import Path
from v22_integration import V22Server

def clock(): return time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6

def region(p, x0, y0, x1, y1):
    return b''.join(p[(y*230+x0)*4:(y*230+x1)*4] for y in range(y0,y1))

def stats(v):
    v=sorted(v)
    return dict(n=len(v),min=v[0],median=statistics.median(v),p95=v[math.ceil(len(v)*.95)-1],max=v[-1]) if v else None

def crossings_for(frames, start, end):
    """Only complete source ON windows; never silently omit a missed cue."""
    rows=[]
    for onset in range(start+337, int(end), 674):
        if onset+337>end: break
        candidates=[s for s in frames if onset<=s['at_ms']<onset+337 and s['source_ms']>=onset]
        first=next((s for s in candidates if s['shift_on']),None)
        rows.append(dict(onset_ms=onset, missed=first is None,
                         first_frame_on=bool(candidates and candidates[0]['shift_on']),
                         latency_ms=None if first is None else first['at_ms']-onset))
    return rows

class Records(list):
    def __init__(self,s,reference): super().__init__(); self.s=s; self.reference=reference
    def append(self,row):
        super().append(row); method,body=row
        request_ms=clock()
        # Disclosed receiver processing delay for EVERY RPC, not a hidden
        # change to the worker's acknowledgement/ownership checks.
        if self.s.processing_delay_ms: time.sleep(self.s.processing_delay_ms/1000)
        if method!=14: return
        rid=int.from_bytes(body[32:36],'big'); pixels=self.s.resources.get(rid)
        if pixels is None: return
        key=region(pixels,0,11,46,36); assert key in self.reference,'unrecognized RPM pixels'
        rpm=self.reference[key]
        self.s.selections.append(dict(at_ms=clock(),request_ms=request_ms,rpm=rpm,shift_on=pixels[(3*230+220)*4]==255,
                                      pixels_sha256=hashlib.sha256(pixels).hexdigest()))

def run(args):
    args.out.mkdir(parents=True,exist_ok=False)
    data=args.reference.read_bytes(); reference={}
    for i in range(470):
        pixels=data[i*230*36*4:(i+1)*230*36*4]
        key=region(pixels,0,11,46,36); assert key not in reference; reference[key]=6200+i
    summary=[]
    modes=[('responsive',0,3,0),('cached-100ms',100,3,0),('slow-service',0,35,0)]
    if args.modes: modes=[m for m in modes if m[0] in args.modes]
    if args.controls: modes=[('source-loss',0,3,900)]
    if args.source_period_ms is not None: modes=[('custom-source',args.source_period_ms,args.service_ms,0)]
    seen={}
    for mode,period,service,cutoff in modes*args.repeats:
        for interval in args.intervals:
            key=(mode,interval);seen[key]=seen.get(key,0)+1
            suffix='' if seen[key]==1 else f'-repeat-{seen[key]}'
            dest=args.out/f'{mode}-{interval}{suffix}';dest.mkdir()
            # Keep the Unix control socket path short, without weakening ownership.
            import tempfile,shutil
            root=Path(tempfile.mkdtemp(prefix='hud-rate-'))
            server=V22Server('gears',root);server.selections=[];server.processing_delay_ms=args.processing_delay_ms;server.requests=Records(server,reference)
            worker=args.workers/f'worker-{interval}';server.start()
            env=dict(os.environ,SUPRA_TEST_DSI_LOG=str(root/'dsi.jsonl'),
                     SUPRA_TEST_SOURCE_PERIOD_MS=str(period),SUPRA_TEST_SERVICE_MS=str(service),
                     SUPRA_TEST_SOURCE_STOP_MS=str(cutoff),SUPRA_V2_SHIFT_MODE=args.shift_mode)
            try:
                before_cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
                p=subprocess.run([str(worker.resolve()),'--parked-v2-wide-combined-candidate',str(args.profile.resolve()),
                                  *(['127.0.0.1']*3),'test-only',str(args.duration),str(root/'journal')],
                                 env=env,capture_output=True,timeout=args.duration+8)
                after_cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
                (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
                result=json.loads(p.stdout)
                assert result['cleanup_verified'] and not server.resources and not server.errors,(result,p.stderr,server.errors)
                if cutoff: assert p.returncode==2 and result['reason']=='rpm_transport:factory feed stale',result
                else: assert p.returncode==0,result
                dsi=[json.loads(l) for l in (root/'dsi.jsonl').read_text().splitlines()]
                journal=[json.loads(l) for l in (root/'journal').read_text().splitlines()]
                start=dsi[0]['at_ms']; replies=[r for r in dsi if r['event']=='reply' and r['function']==0xcd0]
                reqs=[r for r in dsi if r['event']=='request']; selected=[r for r in journal if r.get('frame_selected')]
                # First display setup also selects a frame; correlate subsequent
                # selections by ordered production frame_selected records.
                assert len(server.selections)==len(selected)+1,('worker journal does not cover all selections; use shorter runs without changing retention',len(server.selections),len(selected))
                ages=[];after_receive=[];correlated=[]
                for pixel,entry in zip(server.selections[1:],selected):
                    candidates=[r for r in replies if r['sample_ms']==entry['sample_ms'] and r['rpm']==pixel['rpm']]
                    assert len(candidates)==1,(pixel,entry,candidates)
                    sample=candidates[0]
                    # An OFF phase is expected in flash mode; below-threshold
                    # light is never accepted. The first ON frame is checked
                    # separately against each source epoch, including misses.
                    assert not pixel['shift_on'] or pixel['rpm']>=6500,pixel
                    if args.shift_mode=='steady': assert pixel['shift_on']==(pixel['rpm']>=6500),pixel
                    assert sample['source_ms']<=sample['received_ms']<=pixel['at_ms']<=entry['ack_ms']+2
                    ages.append(pixel['at_ms']-sample['source_ms'])
                    after_receive.append(pixel['at_ms']-sample['sample_ms'])
                    correlated.append(dict(pixel,source_ms=sample['source_ms'],sample_ms=sample['sample_ms']))
                # Check ON crossings against the fixture engine clock, not merely
                # the last request/receipt. Cached mode intentionally delays it.
                windows=crossings_for(correlated,start,server.selections[-1]['at_ms'])
                crossings=[w['latency_ms'] for w in windows if not w['missed']]
                timing=stats(crossings)
                missed=sum(w['missed'] for w in windows)
                first_off=sum(not w['first_frame_on'] for w in windows)
                source_epochs={r['source_ms'] for r in replies}
                row=dict(mode=mode,poll_ms=interval,duration=args.duration,frames=result['frames'],
                         repetition=seen[key],
                         shift_mode=args.shift_mode,processing_delay_per_rpc_ms=args.processing_delay_ms,
                         source_cache_ms=period,service_ms=service,
                         worker_cpu_seconds=after_cpu.ru_utime+after_cpu.ru_stime-before_cpu.ru_utime-before_cpu.ru_stime,
                         rpm_requests=sum(r['function']==0xcd0 for r in reqs),
                         sport_requests=sum(r['function']==0xc7b for r in reqs),
                         rpm_replies=len(replies),distinct_source_epochs=len(source_epochs),
                         max_queued=max(r['queued'] for r in reqs),
                         rpm_reply_rtt_ms=stats([r['received_ms']-r['request_ms'] for r in replies]),
                         receive_to_selection_request_ms=stats(after_receive),
                         source_age_at_selection_ms=stats(ages),
                         threshold_crossing_to_selection_ms=timing,
                         complete_on_windows=len(windows),missed_on_windows=missed,first_frame_off=first_off,
                         target_25ms_p95_50ms_max_pass=bool(timing and not missed and not first_off and timing['p95']<=25 and timing['max']<=50),
                         complete_rpm_pixel_matches=len(correlated),cleanup=True,
                         scope='host production feed/worker; modeled DSI cache/service; loopback selected RPM/shift pixels, not native receiver or physical scanout')
                summary.append(row);print(json.dumps(row),flush=True)
                (root/'selections.json').write_text(json.dumps(server.selections,indent=2))
                (root/'correlated.json').write_text(json.dumps(correlated,indent=2))
                (root/'crossings.json').write_text(json.dumps(windows,indent=2))
            finally:
                server.close()
                (root/'selections.json').write_text(json.dumps(server.selections,indent=2))
                shutil.copytree(root,dest/'raw');shutil.rmtree(root)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('workers','profile','reference','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--intervals',nargs='+',type=int,default=[100,50,20,10,5])
    p.add_argument('--duration',type=int,default=4);p.add_argument('--controls',action='store_true')
    p.add_argument('--modes',nargs='+',choices=['responsive','cached-100ms','slow-service'])
    p.add_argument('--repeats',type=int,default=1)
    p.add_argument('--shift-mode',choices=['steady','flash'],default='steady')
    p.add_argument('--processing-delay-ms',type=float,default=0)
    p.add_argument('--source-period-ms',type=int)
    p.add_argument('--service-ms',type=int,default=3)
    run(p.parse_args())
