#!/usr/bin/env python3
"""Extract exact acknowledged factory list snapshots from a fresh private PCAP.

Offline only. Output is a draft, never vehicle admission. Unknown or ambiguous
streams, unanswered requests and an uncommitted idle focus are rejected.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from extract_someip_pcap import extract
from b00e_perf_text_trial import snapshots

def packets(raw):
    pos=0;out=[]
    while pos<len(raw):
        h=struct.unpack_from('>HHIHHBBBB',raw,pos);n=h[2]+8
        out.append((h,raw[pos+16:pos+n]));pos+=n
    return out

def prepare(data):
    result=extract(data,max_bytes=64*1024*1024,max_packets=65536)
    streams={tuple(s['flow']):s for s in result['streams']};candidates=[]
    for flow,s in streams.items():
        if s['parse_error']:continue
        requests=[(h,b) for h,b in packets(s['data']) if h[0]==0xb00e and h[7]==0]
        if not requests:continue
        reverse=(flow[2],flow[3],flow[0],flow[1]);other=streams.get(reverse)
        if not other or other['parse_error']:continue
        responses={}
        for h,b in packets(other['data']):
            if h[0]==0xb00e:responses.setdefault((h[1],h[3],h[4]),[]).append((h,b))
        models={};seen=set();idle=False;pending=False;usable=True
        for h,b in requests:
            key=(h[1],h[3],h[4]);rr=responses.get(key,[])
            if key in seen or len(rr)!=1:usable=False;break
            seen.add(key);rh,rb=rr[0]
            if rh[7:]!=(128,0) or rh[5:7]!=(1,1):usable=False;break
            if h[1] in (1,7):models={};idle=False;pending=False
            if h[1] in (9,11) and b[:4]==struct.pack('>I',100):
                if rb:usable=False;break
                mid=int.from_bytes(b[4:8],'big');models[mid]=b;pending=True
                if mid==0x65:idle=b[-4:]==b'\xff'*4
            if h[1]==4 and b==struct.pack('>I',100):
                if rb:usable=False;break
                pending=False
        if not usable or pending or not idle or not all(k in models for k in (0x66,0x70,0x71)):continue
        bodies=[models[k] for k in (0x66,0x70,0x71)]
        snapshots(*bodies)
        times=[x['timestamp_us'] for x in s['byte_spans']+other['byte_spans']]
        candidates.append(dict(flow=list(flow),capture_first_us=min(times),capture_last_us=max(times),
            restore_model_body_hex=bodies[0].hex(),restore_selection70_body_hex=bodies[1].hex(),
            restore_selection71_body_hex=bodies[2].hex(),acknowledged_idle_focus_body_hex=models[0x65].hex(),
            snapshot_sha256=[hashlib.sha256(b).hexdigest() for b in bodies]))
    if len(candidates)!=1:raise ValueError('Need exactly one complete acknowledged factory session ending committed idle; found '+str(len(candidates)))
    return dict(candidates[0],pcap_sha256=hashlib.sha256(data).hexdigest(),draft_not_admitted=True,
                limitation='Capture continuity is not a live lease. Verify current boot, identity, V1 pause, normal displays, and no intervening factory writes before admission.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pcap',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    r=prepare(a.pcap.read_bytes());a.output.write_text(json.dumps(r,indent=2)+'\n')
    print('Exact table and two selection snapshots extracted; operator/current-session gates remain required.')
if __name__=='__main__':main()
