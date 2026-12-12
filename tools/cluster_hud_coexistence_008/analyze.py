#!/usr/bin/env python3
"""Measure recorded paired-emulator captures; never synthesize receiver pixels."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('trial',type=Path);p.add_argument('tach_inputs',type=Path)
a=p.parse_args();d=a.trial
session=json.loads((d/'session.json').read_text())
def rgb(label,display):return np.array(Image.open(d/f'{label}-{display}.png').convert('RGB'))
def delta(x,y):
    mask=np.any(x!=y,axis=2);ys,xs=np.where(mask)
    return dict(changed_pixels=int(mask.sum()),bbox=None if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)])
frames={r['label']:{s:rgb(r['label'],s) for s in ('hud','cluster')} for r in session['stages']}
rows=[]
for stage in session['stages']:
    label=stage['label'];row=dict(label=label)
    row['baseline_delta']={s:delta(frames['00-baseline'][s],frames[label][s]) for s in ('hud','cluster')}
    if stage['tach']:
        raw=(a.tach_inputs/f"perf-{stage['tach']['index']:03d}.bgra").read_bytes()
        expected=np.array(Image.frombytes('RGBA',(230,36),raw,'raw','BGRA').convert('RGB'))
        row['hud_tach']=delta(expected,frames[label]['hud'][55:91,207:437])
    rows.append(row)
pairs=[('01-tach-only','02-combined-A'),('02-combined-A','03-combined-B'),
       ('03-combined-B','04-tach-changed-video-B'),('04-tach-changed-video-B','05-video-A-tach-held'),
       ('09-video-resumed','10-video-only-road-detached'),('10-video-only-road-detached','11-road-restored'),
       ('11-road-restored','12-tach-with-pip-detached'),('12-tach-with-pip-detached','13-pip-restored'),
       ('00-baseline','14-handoff-clear'),('00-baseline','99-final-clear')]
comparisons=[]
for before,after in pairs:
    if before in frames and after in frames:
        comparisons.append(dict(before=before,after=after,**{s:delta(frames[before][s],frames[after][s]) for s in ('hud','cluster')}))
r=dict(stages=rows,comparisons=comparisons,cleanup_errors=session['errors'],
       transactions=len(session['transactions']),rejected=sum(t['return_code']!=0 for t in session['transactions']),
       note='Coordinates zero-based, right and bottom exclusive. A bitmap footprint is not a separately owned full display.')
(d/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
