#!/usr/bin/env python3
"""Package original screenshot samples as a GIF sequence; no generated pixels."""
import argparse,hashlib,json,shutil
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('output',type=Path);a=p.parse_args();out=a.output;out.mkdir(exist_ok=False)
run=a.evidence/'worker-receiver-recording';r=json.loads((run/'results.json').read_text())['cases'][0];rows=r['recording'];manifest=[]
for panel in ('hud','cluster'):
 frames=[];duration=[]
 for i,row in enumerate(rows):
  f=run/(row['label']+'-'+panel+'.png');frames.append(Image.open(f).convert('RGB'));duration.append(max(20,round(1000*((rows[i+1]['elapsed_seconds'] if i+1<len(rows) else row['elapsed_seconds']+.25)-row['elapsed_seconds']))));manifest.append(dict(file=str(f.relative_to(a.evidence)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),elapsed_seconds=row['elapsed_seconds']))
 frames[0].save(out/(panel+'-sampled-native.gif'),save_all=True,append_images=frames[1:],duration=duration,loop=0,optimize=False)
for src,dest in [('worker-receiver-09/health-09s-cluster.png','health-cluster.png'),('worker-receiver-09/performance-09s-hud.png','performance-hud.png'),('worker-receiver-09/custom-09s-cluster.png','custom-cluster.png'),('menu-native-01/cache/runs/dual-menu-a/19-restored-settled.png','native-menu-after-restart.png')]:shutil.copyfile(a.evidence/src,out/dest)
(out/'manifest.json').write_text(json.dumps(dict(scope='Actual sampled receiver screenshots, simulated telemetry. GIF is a derived indexed-color presentation using observed sample durations; not a physical refresh-rate recording. Original full RGB PNGs remain in evidence.',samples=manifest),indent=2)+'\n');print(len(rows),'actual paired screenshot samples')
