#!/usr/bin/env python3
"""Read-only capture coverage: content deduplication, strict TCP decode, exact name scan."""
import sys,json,hashlib,collections,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_saved_capture_coverage import packet_audit
root=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
paths=subprocess.check_output(['rg','--files','outputs','work'],cwd=root,text=True).splitlines()
rows={}; names=[b'__ghs_VFSClientConnection',b'TestBmp',b'MaskImage',b'Composite',b'Candera',b'.kmz',b'/mnt/share/nav/']
for name in paths:
 if not name.endswith(('.pcap','.pcapng')):continue
 p=root/name;raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
 if h in rows:rows[h]['sources'].append(name);continue
 r={'sources':[name],'bytes':len(raw),'literal_hits':{n.decode():raw.count(n) for n in names if n in raw}}
 try:r.update(packet_audit(raw))
 except Exception as e:r['excluded_reason']=str(e)
 rows[h]=r
summary={'files':sum(len(x['sources']) for x in rows.values()),'unique':len(rows),'decoded':sum('packets'in x for x in rows.values()),'literal_hit_captures':sum(bool(x['literal_hits'])for x in rows.values()),'services':dict(sum((collections.Counter(x.get('services',{}))for x in rows.values()),collections.Counter())),'sink_selections':dict(collections.Counter(str((e.get('scale'),e.get('width'),e.get('height'),e.get('selection')))for x in rows.values()for e in x.get('sink_events',[])if e.get('type')=='selection')),'exclusions':dict(collections.Counter(x['excluded_reason']for x in rows.values()if'excluded_reason'in x))}
(out/'capture-inventory.json').write_text(json.dumps({'summary':summary,'captures':rows,'limitations':['Raw string absence is not semantic absence: compression and numeric IDs hide names.','Parser only decodes classic Ethernet IPv4 TCP; UDP ignored and MOST side-channel not decoded.','Only loose files; archive members inventoried separately.','These are captured intervals, not complete startup or all service methods.']},indent=2)+'\n');print(json.dumps(summary,indent=2))
