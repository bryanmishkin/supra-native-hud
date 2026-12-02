#!/usr/bin/env python3
"""Pass-through QEMU launcher adding read-only-observation QMP to the lab GP.

QMP is used only by the paired runner for physical memory snapshots. It does
not supply frame pixels, set registers, invoke guest routines, or pause CPUs.
"""
import json,os,sys
from pathlib import Path
actual=os.environ['AUTONATIVE_QEMU_REAL'];args=sys.argv[1:]
if '-M' in args and args[args.index('-M')+1]=='minidig':
 args+=['-qmp','unix:'+os.environ['AUTONATIVE_QMP']+',server=on,wait=off']
 assert not any(x in args for x in ('-gdb','-S','-s'))
 Path(os.environ['AUTONATIVE_LAUNCH_RECEIPT']).write_text(json.dumps({'argv':[actual]+args,'debugger_attached':False,'qmp_scope':'Observation only; runner records all commands'},indent=2))
os.execv(actual,[actual]+args)
