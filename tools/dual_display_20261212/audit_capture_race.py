#!/usr/bin/env python3
"""Verify the observed native shutdown race from closed, immutable run evidence."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert not a.output.exists();e=a.evidence
trace=e/'capture-rootcause-09/plugin-events.jsonl'
rows=[json.loads(x) for x in trace.read_text().splitlines()]
i=next(i for i,r in enumerate(rows) if r['kind']=='stop-reset-return' and r['r'][0]==74)
assert rows[i]['pool'][44]==2
tail=rows[i:]
def first(kind):return next(r for r in tail if r['kind']==kind)
arm=first('kernel-async-enter');armed=first('kernel-async-return');stop=first('capture-stop-return');start=first('capture-start-return')
assert arm['pool'][44]==2 and arm['activity']==rows[i]['activity']
assert armed['r'][0]==0 and armed['pool'][44]==2 and armed['activity_words'][7]&255==59
assert stop['r'][0]==0 and stop['pool'][44]==0 and stop['activity_words'][7]&255==59
assert start['r'][0]==59 and start['pool'][44]==0 and start['activity_words'][7]&255==59
times=[r['host_ns'] for r in (rows[i],arm,armed,stop,start)];assert times==sorted(times)
frames=e/'worker-receiver-capture-probe-09/native-title-verification.json';f=json.loads(frames.read_text())
custom=next(x for x in f['cases'] if x['case']=='custom')
assert not f['passed'] and all(x['observed']==['health'] and not x['passed'] for x in custom['frames'])
assert all(all(x['exact_final_restoration'].values()) for x in f['cases'])
summaries=[];ids={}
for n in ('01','02','04','05','06','07','08','09'):
 d=e/('capture-rootcause-'+n);r=json.loads((d/'result.json').read_text())
 assert r['runner_returncode']==0 and r['original_image_unchanged']
 t=d/'capture-events.jsonl';events=[json.loads(x) for x in t.read_text().splitlines()]
 starts=[x.get('result',x.get('r',[None])[0]) for x in events if x['kind']=='capture-start-return']
 summaries.append(dict(run=d.name,starts=starts,original_image_unchanged=True,closed=True))
 for q in (d/'result.json',t):ids[str(q.relative_to(e))]=hashlib.sha256(q.read_bytes()).hexdigest()
for q in (trace,frames,e/'regression-capture-latch-01.json',e/'regression-capture-stop-03.json'):
 ids[str(q.relative_to(e))]=hashlib.sha256(q.read_bytes()).hexdigest()
timeline=[dict(operation=r['kind'],relative_ms=round((r['host_ns']-times[0])/1e6,3),return_or_arg0=r['r'][0],port_state=r['pool'][44],activity_state=r['activity_words'][7]&255) for r in (rows[i],arm,armed,stop,start)]
result=dict(passed=True,scope='Native shutdown race reproduced in stock application under the disclosed paired emulator and observation setup. Debugger timing affects occurrence; this is not proof of a physical vehicle defect or a qualified repair.',
 failure='Activity-clear returns74; callback rearms during stopping; stop ignores failure and leaves activity waiting59; next start returns59.',
 error_names={'74':'ActivityIsNotSuspended','59':'WaitingForSend','76':'IdleActivity'},timeline=timeline,runs=summaries,evidence_sha256=ids,
 visible_result='Custom request retained Health title in all three saved active frames; both complete displays restored on withdrawal.',
 boundaries=['Observed race explains this reproduction; original boot04 has matching capture-failure/stale-panel symptoms but no native-return trace.',
 'No application/firmware patch or injected call. Read-only debugger stops and a host plugin perturb emulator scheduling.',
 'No stock external recovery that resets the orphaned activity has been established.'])
a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(passed=True,timeline=timeline)))
