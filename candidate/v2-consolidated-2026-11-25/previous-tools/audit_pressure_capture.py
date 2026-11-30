#!/usr/bin/env python3
"""Recompute candidate pressure values from historical JSONL; no vehicle I/O.
This validates recorded arithmetic/timing only, never physical pressure or sensor identity.
"""
import argparse, hashlib, json, math, statistics, zipfile
from pathlib import Path

CONVERSION = 0.1450377377
DIDS = ('4205', '4201')

def require(condition, message):
    if not condition:
        raise ValueError(message)

def pressure(row):
    did = row['pressure_did']
    require(did in DIDS and row.get('truncated') is False, 'unexpected/truncated reply')
    raw = bytes.fromhex(row['reply_hex'])
    require(len(raw)==5 and raw[:3] == bytes.fromhex('62'+did), 'invalid positive reply')
    request, received = row['requested_ms'], row['received_ms']
    require(type(request) is int and type(received) is int and 0<=request<=received<=request+100, 'bad timestamp/latency')
    v = int.from_bytes(raw[3:], 'big')
    require(0<v<65535, 'invalid raw pressure')
    kpa = v/(128 if did=='4205' else 256)
    require((0<kpa<=400 if did=='4205' else 50<=kpa<=120), 'range')
    return dict(did=did, raw=v, kpa=kpa, requested_ms=request, received_ms=received, latency_ms=received-request)

def analyze(text, combined=False):
    pending=[]; pairs=[]; frames=[]; rpm=[]; last_received=None; expected=0
    for line in text.splitlines():
        if not line.strip(): continue
        r=json.loads(line)
        if 'pressure_did' in r:
            p=pressure(r)
            require(p['did']==DIDS[len(pending)] if len(pending)<2 else False,'bad pair order')
            require(last_received is None or p['requested_ms']>=last_received,'nonmonotonic request')
            pending.append(p);last_received=p['received_ms']
        elif 'boost_candidate' in r:
            require(r['boost_candidate'] is True and len(pending)==2, 'invalid or missing pair')
            a,b=pending; pending=[]
            require(b['received_ms']-a['requested_ms']<=100,'pair exceeds deadline')
            for x,key in [(a,'absolute'),(b,'ambient')]:
                require(r[key+'_ms']==x['requested_ms'] and abs(r[key+'_kpa']-x['kpa'])<=0.00000051,'logged conversion mismatch')
            pairs.append(dict(absolute_kpa=a['kpa'],ambient_kpa=b['kpa'],psi=(a['kpa']-b['kpa'])*CONVERSION,first_request_ms=a['requested_ms'],last_receive_ms=b['received_ms'],pair_ms=b['received_ms']-a['requested_ms'],max_reply_ms=max(a['latency_ms'],b['latency_ms']),skew_ms=b['requested_ms']-a['requested_ms']))
        elif 'v2_frame' in r:
            require(combined and r['v2_frame'] is True and r['boost_visible'] is True,'unexpected or hidden frame')
            require(len(pairs)==len(frames)+1,'frame/pair mismatch')
            psi=r['boost_psi'];require(type(psi) in (float,int) and math.isfinite(psi) and abs(psi-pairs[-1]['psi'])<=0.00000051,'display arithmetic mismatch')
            frames.append(psi)
        elif 'rpm' in r and 'frame' in r and 'sample_ms' in r:
            require(type(r['sample_ms']) is int and type(r['frame']) is int and type(r['rpm']) in (int,float) and math.isfinite(r['rpm']) and 0<=r['rpm']<=7700,'invalid rpm record')
            rpm.append(r)
        elif 'boost_probe_completed' in r:
            require(r['boost_probe_completed'] is True and r['hud_writes']==0 and r['valid_pairs']==len(pairs) and r['conversion_validated'] is False,'probe summary mismatch')
    require(not pending and pairs,'incomplete/empty pressure capture')
    if combined:
        require(len(frames)==len(pairs),'missing display frame')
        # First frame has no standalone RPM journal record in this historical worker.
        require(len(rpm)==len(pairs)-1,'unexpected RPM journal count')
        require([r['frame'] for r in rpm]==list(range(2,len(pairs)+1)),'RPM frame numbering')
        require(all(x['sample_ms']<y['sample_ms'] for x,y in zip(rpm,rpm[1:])),'RPM timestamps not increasing')
    else: require(not frames and not rpm,'unexpected display/RPM data in pressure-only capture')
    def bounds(key):
        a=[p[key] for p in pairs];return [min(a),max(a)]
    return dict(pairs=len(pairs),decoded_replies=len(pairs)*2,validated_logged_display_frames=len(frames),rpm_records=len(rpm),rpm_range=[min(r['rpm'] for r in rpm),max(r['rpm'] for r in rpm)] if rpm else None,max_rpm_gap_ms=max((y['sample_ms']-x['sample_ms'] for x,y in zip(rpm,rpm[1:])),default=None),absolute_kpa_range=bounds('absolute_kpa'),ambient_kpa_range=bounds('ambient_kpa'),derived_psi_range=bounds('psi'),mean_derived_psi=statistics.mean(p['psi'] for p in pairs),pair_latency_ms_range=bounds('pair_ms'),max_reply_latency_ms=max(p['max_reply_ms'] for p in pairs),max_pair_skew_ms=max(p['skew_ms'] for p in pairs),positive_pairs=sum(p['psi']>0 for p in pairs),positive_over_1psi=sum(p['psi']>1 for p in pairs),max_pair_start_gap_ms=max((y['first_request_ms']-x['first_request_ms'] for x,y in zip(pairs,pairs[1:])),default=None),observations=pairs)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    files={'connected_probe':'session/boost-probe-01.jsonl','combined':'session/v2-03/active.jsonl','cable_free_overlap':'session/cable-free/cable-free-1.jsonl','cable_free_2':'session/cable-free/cable-free-2.jsonl','cable_free_3':'session/cable-free/cable-free-3.jsonl'}
    result={'archive_sha256':hashlib.sha256(a.archive.read_bytes()).hexdigest(),'conversion_physically_validated':False,'sensor_semantics_validated':False,'scope':'Archived reply arithmetic/timing only. Cable-free labels rely on historical operator timeline, not independently measured cable state.','runs':{}}
    with zipfile.ZipFile(a.archive) as z:
        for key,suffix in files.items():
            matches=[n for n in z.namelist() if n.endswith(suffix)];require(len(matches)==1,'missing/ambiguous journal')
            content=z.read(matches[0]);r=analyze(content.decode(),key=='combined');r['source_member']=matches[0];r['source_sha256']=hashlib.sha256(content).hexdigest();require(r['pairs']==(120 if key=='combined' else 40),'unexpected pair count');result['runs'][key]=r
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:{a:b for a,b in v.items() if a!='observations'} for k,v in result['runs'].items()},indent=2))
if __name__=='__main__': main()
