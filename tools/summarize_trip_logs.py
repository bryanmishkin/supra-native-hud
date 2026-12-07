#!/usr/bin/env python3
"""Offline retained-session inventory. Never contacts a vehicle or repairs logs."""
import argparse,hashlib,json
from pathlib import Path
def summarize(root):
 sessions=[];bad_metadata=[]
 for start in sorted(root.glob('trip-*.start.json')):
  try:
   meta=json.loads(start.read_text())
   if not isinstance(meta,dict) or type(meta.get('generation')) is not int:raise ValueError('invalid generation')
  except (ValueError,UnicodeError):
   bad_metadata.append(dict(name=start.name,sha256=hashlib.sha256(start.read_bytes()).hexdigest()));continue
  base=start.name[:-11];events=[];bad=0;files=[]
  for suffix in ('.previous.jsonl','.jsonl'):
   p=root/(base+suffix)
   if not p.is_file():continue
   data=p.read_bytes();files.append(dict(name=p.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
   for line in data.splitlines(keepends=True):
    try:
     if not line.endswith(b'\n'):raise ValueError('partial record')
     row=json.loads(line)
     if not isinstance(row,dict):raise ValueError('non-object record')
     events.append(row)
    except (ValueError,UnicodeError):bad+=1
  sessions.append(dict(start=meta,files=files,events=len(events),malformed_or_partial=bad,dropped_records=sum(r.get('dropped_records',0) for r in events),segments_rotated=sum(bool(r.get('segment_rotated')) for r in events),boost_failures=[r for r in events if r.get('boost_event')=='failure'],recoveries=[r for r in events if r.get('boost_event')=='recovered'],worker_exits=[r for r in events if r.get('worker_exit')],clean_terminal=any(r.get('resident_terminal') and r.get('cleanup_proven') for r in events)))
 return dict(scope='Finite retained resident sessions, not proof of every drive or lossless power-off persistence',bad_metadata=bad_metadata,sessions=sorted(sessions,key=lambda r:r['start']['generation']))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();body=json.dumps(summarize(a.directory),indent=2)+'\n'
 if a.output:
  with a.output.open('x') as f:f.write(body)
 else:print(body,end='')
