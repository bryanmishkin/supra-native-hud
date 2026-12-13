#!/usr/bin/env python3
"""Check observed request-line spacing in a closed private emulator boot."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--require-hold',action='store_true');a=p.parse_args()
assert not a.output.exists();assert (a.run/'boot/exit.json').is_file(),'Only closed observations qualify'
f=a.run/'link-requests.jsonl';raw=f.read_bytes();rows=[json.loads(x) for x in raw.splitlines()]
events=[x for x in rows if 'ns' in x];assert len(events)>=100
changes=[dict(previous_ns=x['ns'],ns=y['ns'],delta_ns=y['ns']-x['ns'],level=y['level']) for x,y in zip(events,events[1:]) if x['level']!=y['level']]
assert all(x['delta_ns']>=0 for x in changes)
bad=[x for x in changes if x['delta_ns']<300000]
r=dict(scope=__doc__,sha256=hashlib.sha256(raw).hexdigest(),records=len(events),changes=len(changes),minimum_ns=min(x['delta_ns'] for x in changes),under_300us=len(bad),examples=bad[:20],truncated=any(x.get('truncated') for x in rows),required_hold=a.require_hold,passed=not a.require_hold or not bad,physical_timing_claim=False)
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('passed','records','minimum_ns','under_300us','truncated')}))
raise SystemExit(0 if r['passed'] else 2)
