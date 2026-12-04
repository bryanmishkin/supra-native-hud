#!/usr/bin/env python3
"""Read copied boost journals; never connects to the car or modifies evidence."""
import argparse,collections,hashlib,json
from pathlib import Path
def summarize(paths):
 out={'files':[],'events':[],'failure_categories':{},'invalid_lines':0,'duplicate_events':0,
      'scope':'Saved software events only; no visual timing, sensor calibration or unseen failure cause is inferred.'}
 seen=set();counts=collections.Counter()
 for path in paths:
  digest=hashlib.sha256();rows=bad=0
  with path.open('rb') as f:
   for line in f:
    digest.update(line)
    if len(line)>65536 or not line.endswith(b'\n'):bad+=1;continue
    try:r=json.loads(line)
    except (ValueError,UnicodeError):bad+=1;continue
    rows+=1
    if r.get('boost_event') not in ('failure','recovered'):continue
    key=(r.get('worker_pid'),r.get('reader_start_ms'),r.get('cycle'),r['boost_event'])
    if key in seen:out['duplicate_events']+=1;continue
    seen.add(key);out['events'].append(dict(r,file=str(path)))
    if r['boost_event']=='failure':counts[str(r.get('did'))+'/'+str(r.get('stage'))+'/'+str(r.get('reason'))]+=1
  out['files'].append({'path':str(path),'sha256':digest.hexdigest(),'complete_json_rows':rows,'invalid_or_partial_lines':bad});out['invalid_lines']+=bad
 out['failure_categories']=dict(counts)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('files',nargs='+',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();result=json.dumps(summarize(a.files),indent=2)+'\n'
 if a.output:
  with a.output.open('x') as f:f.write(result)
 else:print(result,end='')
