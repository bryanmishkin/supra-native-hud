#!/usr/bin/env python3
"""Independent PCAP replay of the existing native revocation guard. Offline only.
No packet generation, live sockets, activation or inferred warning-clear state.
"""
import argparse, collections, ctypes, hashlib, json, struct, zipfile
from pathlib import Path
from extract_someip_pcap import extract
from inspect_someip_stream import inspect

CLUSTER = '160.48.199.96'
HU = '160.48.199.119'
CODES = ['ignore','own','factory','unknown']

def original_packets(data, lib):
    endian = {b'\xd4\xc3\xb2\xa1':'<',b'\xa1\xb2\xc3\xd4':'>'}.get(data[:4])
    if not endian: raise ValueError('expected classic PCAP')
    pos = 24; records = {}; index = 0
    while pos < len(data):
        if len(data)-pos < 16: raise ValueError('truncated record')
        sec,usec,cap,wire=struct.unpack_from(endian+'IIII',data,pos);pos+=16
        b=data[pos:pos+cap];pos+=cap
        if len(b)!=cap:raise ValueError('truncated packet')
        index+=1
        a=(ctypes.c_ubyte*len(b)).from_buffer_copy(b)
        # The sentinel own IP/port intentionally match no actual recorded flows.
        kind=lib.classify(a,len(b),wire,0x7f000001,65535,0xa030c760)
        if not 0<=kind<len(CODES):raise ValueError('unknown classifier result')
        records[index]=(sec*1000000+usec,CODES[kind])
    return records

def spans_for_message(spans, start, end):
    # All byte coverage is independently checked by extract(). Include every
    # overlapping original packet, including identical retransmissions.
    overlaps=[s for s in spans if s['offset']<end and s['offset']+s['bytes']>start]
    if not overlaps:raise ValueError('message lacks source spans')
    # Capture completion is earliest arrival of a complete byte cover, not the
    # last possible retransmission. Do not assign exact vehicle action time.
    cover=[]
    for s in sorted(overlaps,key=lambda s:(s['timestamp_us'],s['packet'])):
        cover.append((max(start,s['offset']),min(end,s['offset']+s['bytes'])))
        at=start
        for a,b in sorted(cover):
            if a>at:break
            at=max(at,b)
        if at==end:
            return overlaps,s['timestamp_us']
    raise ValueError('incomplete source coverage')

def message_class(flow,service,method,kind,rc):
    src,sport,dst,dport=flow
    if (src,dst)==(CLUSTER,HU):
        if service==0xb011 and sport==30501 and method==0x8002 and kind==2 and rc==0:
            return 'check_control_notification'
        if service==0xb011 and sport==30501 and method==1 and kind==128:
            return 'check_control_reply'
        if service==0xb009 and sport==30503 and method==0x8001 and kind==2 and rc==0:
            return 'display_sink_notification'
    if (src,dst)==(HU,CLUSTER):
        if service==0xb011 and dport==30501 and method==1 and kind==0:
            return 'check_control_request'
        if service==0xb009 and dport==30503 and method==1 and kind==1:
            return 'display_sink_completion'
        if service==0xb00e and dport==30502 and method in (3,4,9,11) and kind==0:
            return 'factory_list_request'
    return None

def analyze(z, member, lib):
    raw=z.read(member);r=extract(raw,max_bytes=64*1024*1024,max_packets=65536)
    base=member.rsplit('/',1)[0]
    inventory=json.loads(z.read(base+'/inventory.json'))
    status=json.loads(z.read(base+'/status.json'))
    archived={tuple(s['flow']):s for s in inventory['streams']}
    packets=original_packets(raw,lib)
    assert len(packets)==r['packets']==inventory['packets']
    assert len(r['streams'])==len(archived)
    first=min(t for t,_ in packets.values());events=[];total=0;full=0
    for s in r['streams']:
        flow=tuple(s['flow']);prior=archived[flow];b=s['data']
        assert s['sha256']==prior['sha256']==hashlib.sha256(z.read(base+'/'+prior['file'])).hexdigest()
        assert b==z.read(base+'/'+prior['file'])
        assert s['byte_spans']==prior['byte_spans']
        if s['parse_error']:raise ValueError(s['parse_error'])
        full+=1;total+=inspect(b)['messages'];pos=0
        while pos<len(b):
            service,method,n,client,session,pv,iv,kind,rc=struct.unpack_from('>HHIHHBBBB',b,pos)
            end=pos+n+8
            category=message_class(flow,service,method,kind,rc)
            if category:
                spans,ts=spans_for_message(s['byte_spans'],pos,end)
                # A frame can contain multiple messages; the packet classifier
                # applies to the full original frame, not the decoded body.
                kinds=sorted(set(packets[x['packet']][1] for x in spans))
                events.append({'category':category,'service':f'{service:04x}','method':f'{method:04x}',
                               'direction':'cluster_to_hu' if flow[0]==CLUSTER else 'hu_to_cluster',
                               'service_port':flow[1] if flow[0]==CLUSTER else flow[3],
                               'time_from_capture_start_ms':(ts-first)/1000,
                               'stream_sha256':s['sha256'],'offset':pos,'bytes':end-pos,
                               'original_packet_classes':kinds,'packet_count':len({x['packet'] for x in spans}),
                               'message_sha256':hashlib.sha256(b[pos:end]).hexdigest(),
                               'missed_by_this_packet_classifier':all(k=='ignore' for k in kinds)})
            pos=end
    events.sort(key=lambda x:x['time_from_capture_start_ms'])
    by_cat={}
    for k in sorted({e['category'] for e in events}):
        subset=[e for e in events if e['category']==k]
        by_cat[k]={'count':len(subset),'ignored_all_packets':sum(e['missed_by_this_packet_classifier'] for e in subset),'first_ms':subset[0]['time_from_capture_start_ms'],'last_ms':subset[-1]['time_from_capture_start_ms']}
    return {'phase':member.split('/')[0],'pcap_sha256':hashlib.sha256(raw).hexdigest(),'packets':len(packets),'raw_guard_counts':dict(collections.Counter(k for _,k in packets.values())),'matched_streams':full,'framed_messages':total,'archived_capture_valid':status.get('capture_valid'),'archived_startup_covered':status.get('startup_covered'),'categories':by_cat,'events':events}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('native_guard',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    lib=ctypes.CDLL(str(a.native_guard.resolve()));lib.classify.argtypes=[ctypes.POINTER(ctypes.c_ubyte),ctypes.c_size_t,ctypes.c_size_t,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];lib.classify.restype=ctypes.c_int
    with zipfile.ZipFile(a.archive) as z:
        rows=[analyze(z,n,lib) for n in sorted(z.namelist()) if n.endswith('/traffic.pcap')]
    totals=collections.Counter();misses=collections.Counter()
    for r in rows:
        for k,v in r['categories'].items():totals[k]+=v['count'];misses[k]+=v['ignored_all_packets']
    summary={'captures':len(rows),'packets':sum(r['packets'] for r in rows),'streams':sum(r['matched_streams'] for r in rows),'messages':sum(r['framed_messages'] for r in rows),'category_counts':dict(totals),'category_ignored_by_replayed_guard':dict(misses),'classifier_binary_sha256':hashlib.sha256(a.native_guard.read_bytes()).hexdigest(),'grants_idle_permission':False,'all_streams_matched_archived_bytes_and_spans':True}
    out={'summary':summary,'captures':rows,'limitations':['Source capture startup validity false: no proof of full initial state, message boundary origin, actual live warning state or first physical appearance.','Positive message associations are not a warning-clear signal.','Guard replay uses a sentinel own endpoint; it isolates raw classifier, not the supervisor authorization flow or actual installed V1.','Exact capture-time completion based on overlapping TCP spans; camera/operator clocks not synchronized.','No sender, no installed changes, no operational permission.']}
    a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
