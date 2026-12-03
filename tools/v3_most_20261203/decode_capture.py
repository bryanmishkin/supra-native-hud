"""Offline decoding of a bounded passive SocketIPC PCAP and clock sidecar.

Requires observed SYN for each directional stream. Never attempts heuristic
framing from a mid-connection capture, or across a gap/conflicting retransmit.
"""
import argparse
import hashlib
import json
from pathlib import Path
from capture_coverage import inspect, packets, MAX_FILE
from socketipc import Decoder


def decode(path, sidecar, emit, category):
    if path.stat().st_size>MAX_FILE:raise ValueError('capture_size_bound')
    clocks={}; summary=None; start=None; sidecar_errors=[]; packet_rows={}
    if sidecar:
        if sidecar.stat().st_size>32*1024*1024:raise ValueError('sidecar_size_bound')
        for line in sidecar.read_text().splitlines():
            row=json.loads(line)
            if row.get('kind')=='capture_start':start=row
            if row.get('kind')=='packet':
                if row['packet'] in packet_rows:sidecar_errors.append('duplicate_packet_clock')
                packet_rows[row['packet']]=row
                clocks[row['packet']]=row['monotonic_s']
            if row.get('kind')=='capture_summary':summary=row
    data=path.read_bytes();audit,streams=inspect(data)
    digest=hashlib.sha256(data).hexdigest()
    if sidecar:
        if not start or not summary:sidecar_errors.append('incomplete_clock_sidecar')
        if summary and (summary.get('packets')!=audit['packets'] or summary.get('pcap_bytes')!=len(data)):
            sidecar_errors.append('capture_summary_mismatch')
        if set(packet_rows)!=set(range(1,audit['packets']+1)):sidecar_errors.append('packet_clock_count_mismatch')
        previous=None
        try:
            for meta,_ in packets(data):
                row=packet_rows.get(meta['number'])
                if row is None:continue
                timestamp=row['pcap_sec']*10**9+row['pcap_usec']*1000
                if (timestamp,row['captured'],row['original'])!=(meta['timestamp_ns'],meta['captured'],meta['original']):
                    sidecar_errors.append('packet_clock_provenance_mismatch')
                if previous is not None and row['monotonic_s']<previous:sidecar_errors.append('nonmonotonic_clock')
                previous=row['monotonic_s']
        except ValueError:
            pass  # inspect() already records the container error.
        if start and not start.get('offline') and summary and not summary.get('kernel_stats_valid'):
            sidecar_errors.append('kernel_loss_counters_unavailable')
    emit(dict(kind='capture_audit',sha256=digest,path=str(path),capture=audit,recorder_summary=summary,
              clock_sidecar_errors=sorted(set(sidecar_errors))))
    drops=summary and (summary.get('kernel_drops') or summary.get('interface_drops') or
                      summary.get('budget_dropped_packets') or summary.get('reason') not in ('eof','duration'))
    for flow,stream in zip(audit['flows'],streams):
        direction=('%s:%s -> %s:%s'%(*flow['source'],*flow['destination']))
        if not flow['decode_eligible'] or drops or audit['errors'] or audit['peer_fragments'] or sidecar_errors:
            emit(dict(kind='stream_not_decoded',direction=direction,generation=flow['generation'],
                      reason='missing_SYN_or_gap_or_conflict_or_capture_loss',coverage=flow))
            continue
        d=Decoder(emit,direction,category)
        for ref in flow['provenance']:
            start=ref['stream_offset'];count=ref['bytes']
            meta=dict(ref,pcap_sha256=digest,generation=flow['generation'],
                      monotonic_s=clocks.get(ref['packet']),
                      monotonic_scope='packet delivery to recorder; null if original capture lacks clock sidecar')
            d.feed(stream[start:start+count],meta)
        d.finish()
    return audit


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pcap',type=Path);p.add_argument('--sidecar',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--category',required=True,choices=['original_capture','synthetic_control'])
    a=p.parse_args()
    with a.out.open('x') as f:decode(a.pcap,a.sidecar,lambda row:f.write(json.dumps(row)+'\n'),a.category)
