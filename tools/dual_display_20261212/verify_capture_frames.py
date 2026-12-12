#!/usr/bin/env python3
"""Reject retained layout pixels even when transport and cleanup succeeded.

Compares static title pixels with prior actual receiver screenshots. This is a
layout/factory-preservation guard, not proof of every numeric frame or latency.
Short handoff controls without an active screenshot are explicitly unevaluated.
"""
import argparse,hashlib,json,re
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser(description=__doc__)
for n in ('run','reference','baseline','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();assert not a.output.exists()
def load(p):return Image.open(p).convert('RGB')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
refs={k:load(a.reference/(k+'-09s-cluster.png')).crop((960,132,1160,155)) for k in ('performance','health','custom')}
base={k:load(a.baseline/('00-baseline-'+k+'.png')) for k in ('hud','cluster')}
results=json.loads((a.run/'results.json').read_text());rows=[]
for case in results['cases']:
 name=case['name']
 if name not in refs:continue
 candidates=sorted(a.run.glob(name+'-*s-cluster.png'))
 # Recorded sequences may include startup/withdrawal. Use only active samples
 # with at least two seconds of startup margin, before any explicit handoff.
 for event in case.get('recording',[]):
  t=event['elapsed_seconds']
  if t>=2 and case.get('handoff') is None:candidates.append(a.run/(event['label']+'-cluster.png'))
 matches=[]
 for f in candidates:
  im=load(f);title=im.crop((960,132,1160,155))
  matched=[k for k,v in refs.items() if ImageChops.difference(v,title).getbbox() is None]
  matches.append(dict(file=f.name,sha256=sha(f),expected=name,observed=matched,passed=name in matched))
 final={s:ImageChops.difference(load(a.run/(name+'-final-'+s+'.png')),base[s]).getbbox() is None for s in base}
 rows.append(dict(case=name,evaluated=bool(matches),frames=matches,exact_final_restoration=final,
   passed=bool(matches) and all(x['passed'] for x in matches) and all(final.values())))
result=dict(scope=__doc__,passed=bool(rows) and all(x['passed'] for x in rows),cases=rows,
 identities={str(f):sha(f) for f in [a.run/'results.json']+[a.reference/(k+'-09s-cluster.png') for k in refs]})
a.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(passed=result['passed'],cases=[dict(name=x['case'],evaluated=x['evaluated'],passed=x['passed']) for x in rows])))
raise SystemExit(0 if result['passed'] else 1)
