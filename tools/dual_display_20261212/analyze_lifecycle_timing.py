#!/usr/bin/env python3
"""Correlate read-only GP lifecycle observations with FP MIPI writes.

Both files use C CLOCK_MONOTONIC nanoseconds. Missing/multiple native boundaries
are reported explicitly; this never invents ordering from serial log lines.
"""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('paired','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();assert not a.output.exists()
assert (a.paired/'result.json').exists(),'Only closed boots can be audited'
paths=[a.paired/'plugin-events.jsonl',a.paired/'gdc.jsonl']
gp=[json.loads(s)for s in paths[0].read_text().splitlines()]
fp=[json.loads(s)for s in paths[1].read_text().splitlines()]
assert not any(x.get('truncated')for x in gp+fp),'Truncated evidence cannot establish full lifecycle coverage'
gp=[x for x in gp if 'host_ns'in x];fp=[x for x in fp if 'host_ns'in x]
assert all(x['host_ns']<=y['host_ns']for rows in (gp,fp)for x,y in zip(rows,rows[1:]))
control=[x for x in gp if x['kind']=='factory-capture-control'and x['r'][0]in(16,17)]
stops=[]
for i,c in enumerate(control):
 if c['r'][0]!=17:continue
 end=control[i+1]['host_ns']if i+1<len(control)else max([x['host_ns']for x in gp+fp]+[c['host_ns']])+1
 window=[x for x in gp if c['host_ns']<=x['host_ns']<end]
 source=[x for x in fp if c['host_ns']<=x['host_ns']<end and x['address']==0x4d008]
 row=dict(control_host_ns=c['host_ns'],next_control_host_ns=end if i+1<len(control)else None,
   source_writes=[dict(value=x['value'],after_control_ms=(x['host_ns']-c['host_ns'])/1e6,fp_ns=x['ns'])for x in source])
 marks={}
 for name in ('capture-stop-enter','stop-reset-return','stop-drain-return','capture-stop-return'):
  selected=[x for x in window if x['kind']==name]
  row[name]=[dict(result=x['r'][0],after_control_ms=(x['host_ns']-c['host_ns'])/1e6)for x in selected]
  if len(selected)==1:marks[name]=selected[0]
 off=[x for x in source if x['value']==0]
 if len(off)==1 and 'stop-reset-return'in marks:
  row['source_off_minus_activity_clear_ms']=(off[0]['host_ns']-marks['stop-reset-return']['host_ns'])/1e6
 row['all_boundaries_unique']=len(off)==1 and len(marks)==4
 stops.append(row)
result=dict(scope=__doc__,controls=[x['r'][0]for x in control],stop_cycles=stops,
 start_results=[x['r'][0]for x in gp if x['kind']=='capture-start-return'],
 inputs={str(f):hashlib.sha256(f.read_bytes()).hexdigest()for f in paths},
 physical_timing_claim=False,qualification=json.loads((a.paired/'result.json').read_text()))
a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(stops=len(stops),start_results=result['start_results'],complete_stops=sum(x['all_boundaries_unique']for x in stops))))
