#!/usr/bin/env python3
"""Pause only a fresh research GP boot so native startup calls can be observed."""
import os,sys
args=sys.argv[1:]
if '-M' in args and args[args.index('-M')+1]=='minidig':args+=['-S']
os.execv(os.environ['NAMED_RUNTIME_QEMU_REAL'],[os.environ['NAMED_RUNTIME_QEMU_REAL']]+args)
