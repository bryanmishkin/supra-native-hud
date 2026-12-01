#!/usr/bin/env python3
"""Local V2 settings menu. Saves preferences only; no vehicle connection."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--shift-mode',choices=('steady','flash'));a=p.parse_args()
mode=a.shift_mode
if mode is None:
 print('V2 shift light\n  1. Steady\n  2. Flash (4 Hz)')
 answer=input('Select 1 or 2: ').strip()
 if answer not in ('1','2'):p.error('Choose 1 or 2; settings unchanged')
 mode={'1':'steady','2':'flash'}[answer]
settings=dict(schema=1,layout='wide',shift_mode=mode)
a.output.write_text(json.dumps(settings,indent=2)+'\n');print(a.output)
