#!/usr/bin/env python3
"""Read-only bounded disassembly for the two pinned native application maps."""
import argparse
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('family', choices=['mid', 'supra'])
p.add_argument('address', type=lambda x: int(x, 16))
p.add_argument('length', type=lambda x: int(x, 16))
p.add_argument('--root', type=Path, default=Path.cwd())
a = p.parse_args()
if a.family == 'mid':
    file = a.root / 'outputs/v3-bmw-mid-paired-2026-12-03/work/g30-mid/3318_full.bin'
    offset = a.address + 0x398f000
else:
    file = a.root / 'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
    offset = a.address - 0x10000
with file.open('rb') as f:
    f.seek(offset)
    b = f.read(a.length)
m = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
m.skipdata = True
for i in m.disasm(b, a.address):
    print(f'{i.address:08x}: {i.mnemonic} {i.op_str}')
