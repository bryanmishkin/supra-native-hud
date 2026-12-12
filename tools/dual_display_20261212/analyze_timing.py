#!/usr/bin/env python3
"""Correlate controlled source threshold edges with worker selection ACK logs."""
import argparse,json,statistics
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('output',type=Path);a=p.parse_args();assert not a.output.exists();reports=[]
for name,case in [('timing-baseline-02','mirror'),('timing-dual','performance'),('timing-slow-screen','performance')]:
 root=a.evidence/('worker-receiver-'+name);run=root/case;result=json.loads((root/'results.json').read_text())['cases'][0];source=json.loads((run/'simulated-rpm-source.json').read_text());rows=[]
 for f in sorted(run.glob(case+'.jsonl*')):
  if f.name.endswith('.handoff') or 'pressure' in f.name:continue
  for line in f.read_text().splitlines():
   try:rows.append(json.loads(line))
   except ValueError:raise
 selected=[r for r in rows if r.get('frame_selected')];decisions_all=[r for r in rows if r.get('shift_setting')];on=[r for r in decisions_all if r['active']];crossings=[];missed=[];excluded=[]
 active_start=min(r['monotonic_ms'] for r in decisions_all);active_end=max(r['monotonic_ms'] for r in decisions_all)
 for prev,cur in zip(source,source[1:]):
  if prev['value']>=6500 or cur['value']<6500:continue
  if not active_start<=cur['at_ms']<=active_end:excluded.append(dict(event=cur,reason='outside recorded active rendering window'));continue
  transition=next((r for r in on if cur['at_ms']<=r['monotonic_ms']<cur['at_ms']+450),None)
  ack=next((r for r in selected if transition and r['ack_ms']>=transition['monotonic_ms'] and r['sample_ms']>=cur['at_ms'] and r['ack_ms']<cur['at_ms']+450),None)
  if ack:crossings.append(dict(source_ms=cur['at_ms'],decision_ms=transition['monotonic_ms'],ack_ms=ack['ack_ms'],source_to_decision_ms=transition['monotonic_ms']-cur['at_ms'],source_to_ack_ms=ack['ack_ms']-cur['at_ms']))
  elif cur['at_ms']<source[-1]['at_ms']-500:missed.append(cur)
 latency=[x['source_to_ack_ms'] for x in crossings];decisions=[x['source_to_decision_ms'] for x in crossings]
 reports.append(dict(case=name,crossings=crossings,unmatched_crossings=missed,excluded_source_edges=excluded,active_rendering_window_ms=[active_start,active_end],summary={'matched':len(crossings),'source_to_ack_ms':{'median':statistics.median(latency),'max':max(latency)},'source_to_decision_ms':{'median':statistics.median(decisions),'max':max(decisions)}},cleanup=result['worker'].get('cleanup_verified'),complete_displays_restored=result['complete_displays_restored']))
out=dict(scope='100ms timestamped simulated source, actual production worker decisions and stock receiver selection acknowledgments. Exact baseline except disclosed loopback port fixture. Not real DSI acquisition, ECU age or photon latency; no hard50ms target bound.',runs=reports)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps([{'case':r['case'],**r['summary'],'unmatched':len(r['unmatched_crossings'])} for r in reports],indent=2))
