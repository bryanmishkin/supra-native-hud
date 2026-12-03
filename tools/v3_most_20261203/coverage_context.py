"""Attach retained interface/lifecycle/log provenance to the packet audit."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
from native_chb import ROOT

OUT=ROOT/'outputs/v3-most-rx-2026-12-03'


def main():
    report=json.loads((OUT/'capture-coverage.json').read_text())
    allrows=[]
    for row in report['captures']:
        original=[s['path'] for s in row['sources'] if s['kind']=='loose' and 'sink-port-captures' not in s['path']]
        name=original[0] if original else row['sources'][0]['path']
        sidecars=[];interfaces=set();labels=[];lifecycle=[];stream_inventory=[]
        for source in original:
            p=ROOT/source
            markers=p.parent/'markers.jsonl'
            if markers.is_file():
                lifecycle.append(dict(path=str(markers.relative_to(ROOT)),
                    sha256=hashlib.sha256(markers.read_bytes()).hexdigest(),
                    human_markers=[json.loads(line) for line in markers.read_text().splitlines()],
                    clock_limit='Host confirmation timestamps; do not assert a validated head-unit clock alignment.'))
            inv=p.parent/'inventory.json'
            if inv.is_file():
                d=json.loads(inv.read_text())
                streams=d.get('streams',[]) if isinstance(d,dict) else []
                flows=[s['flow'] for s in streams if isinstance(s,dict) and 'flow' in s]
                if flows:stream_inventory.append(dict(path=str(inv.relative_to(ROOT)),
                    sha256=hashlib.sha256(inv.read_bytes()).hexdigest(),stream_flows=flows,
                    target_flows=[f for f in flows if '160.48.199.253' in f and 5555 in f]))
            for q in p.parent.iterdir():
                if not q.is_file() or q.stat().st_size>256000 or q.suffix not in ('.stderr','.txt','.json','.log'):continue
                if any(x in q.name for x in ('inventory','lifecycle','messages')):continue
                try:text=q.read_text()
                except (UnicodeError,OSError):continue
                matches=[]
                for line in text.splitlines():
                    if len(line)>1000:continue
                    if re.search(r'listening on|"interface"|--capture |capture.*vlan73|capture.*veom0',line):
                        matches.append(line)
                        interfaces.update(re.findall(r'\b(?:vlan\d+|veom\d+|en\d+|lo\d+)\b',line))
                if matches:sidecars.append(dict(path=str(q.relative_to(ROOT)),sha256=hashlib.sha256(q.read_bytes()).hexdigest(),lines=matches))
                if q.name=='result.json':
                    try:
                        d=json.loads(text)
                        lifecycle.append(dict(path=str(q.relative_to(ROOT)),fields={k:d[k] for k in ('capture_valid','startup_covered','creation_exchange_observed','stats','host_start_epoch') if k in d}))
                    except json.JSONDecodeError:pass
        for marker in ('navigation-cycle','navigation-start','navigation-watched','navigation','engine-start','startup','baseline','transition','radio','door','voice','phone'):
            if marker in name:labels.append(marker)
        def iso(ns):return datetime.fromtimestamp(ns/1e9,timezone.utc).isoformat() if ns is not None else None
        allrows.append(dict(sha256=row['sha256'],primary_source=name,aliases=len(row['sources']),
            packets=row['packets'],bytes=row['bytes'],start_utc=iso(row['first_timestamp_ns']),end_utc=iso(row['last_timestamp_ns']),
            interfaces_from_recording_logs=sorted(interfaces),interface_evidence=sidecars,
            interface_limit='Classic PCAP does not store interface names; empty means no unambiguous adjacent recording log found.',
            session_labels=labels,lifecycle_evidence=lifecycle,derived_stream_inventory=stream_inventory,
            lifecycle_limit='Path/session labels alone do not prove exact navigation activation/deactivation times.',
            target_packets=row['target_tcp_packets'],
            target_directions=[dict(source=f['source'],destination=f['destination'],generation=f['generation']) for f in row['flows']],
            target_tcp_completeness='not observable: no target packets' if not row['target_tcp_packets'] else row['flows'],
            capture_truncated_packets=row['capture_truncated_packets'],errors=row['errors']))
    sources=['outputs/car-session-passive-2026-11-16/connections-navigation-start.txt',
             'outputs/car-session-consolidated-2026-11-16/bundle/sockets.txt',
             'outputs/car-session-consolidated-2026-11-16/live-draw/sockets.txt',
             'outputs/car-session-passive-2026-11-16/navigation-watched/preflight.txt']
    retained=[]
    for name in sources:
        p=ROOT/name
        lines=[dict(line=i,text=s) for i,s in enumerate(p.read_text().splitlines(),1)
               if '.253.5555' in s or ('veom0' in s and ('160.48.199' in s or 'flags=' in s)) or 'inet 160.48.199.254' in s]
        retained.append(dict(path=name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),lines=lines))
    result=dict(captures=allrows,retained_socket_and_interface_evidence=retained,
                finding='Established .254:65521 -> .253:5555 is recorded in original netstat logs; route/interface is veom0. Audited PCAPs have zero peer packets. No payload/provider conclusion follows from the connection alone.')
    (OUT/'coverage-context.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# Retained capture coverage','', '| Source | Packets | UTC window | Interface logged | Session labels | Target packets |', '| --- | ---: | --- | --- | --- | ---: |']
    for r in allrows:
        lines.append('| '+r['primary_source']+' | '+str(r['packets'])+' | '+str(r['start_utc'])+' → '+str(r['end_utc'])+' | '+(', '.join(r['interfaces_from_recording_logs']) or 'unresolved')+' | '+', '.join(r['session_labels'])+' | '+str(r['target_packets'])+' |')
    (OUT/'capture-inventory.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(captures=len(allrows),recorded_socket_observations=len(retained))))


if __name__=='__main__':main()
