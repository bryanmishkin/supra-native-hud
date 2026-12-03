"""Read-only exact High/RR comparison of two concrete Mid/Supra edges."""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

import numpy as np
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--root', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
sys.path.insert(0, str(a.root / 'work/hmiemu-reference'))
from hmiemu.families.g30_high.statechart import Chart

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
result = {}
builds = [
    ('high005_010_007', '00003314-005_010_007',
     'f1990d2192b0e9510d6e438fcac054878bb1b67ae076985641a5eb9d721bec3b',
     0x437a94, 0x95e624, 0x88a814, 0x88ad18, 479),
    ('rr008_000_000', '000051d7-008_000_000',
     'ee9b30e134c6da33dcfadcebc44bfbc9c538b8fe17b189a3d47d53ef64afb17c',
     0x330a08, 0x75b058, 0x69f15c, 0x69f4b0, 21),
]
for family, component, expected, predicate, primary, lo, hi, hud_action in builds:
    path = a.root / 'outputs/v3-bmw-45940-boots-2026-12-03' / component / 'boot/49800000.bin'
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    d = bytes(65536) + raw
    chart = Chart(d)
    transitions = list(chart.transitions())
    used = {v for t in transitions for v in t['act']}
    n = max(used) + 1
    # Null entries exactly match action IDs absent from the validated chart.
    expected_present = np.array([i in used for i in range(n)])
    candidates = []
    for base in range(lo, hi + 1, 4):
        values = np.frombuffer(d, dtype='<u4', count=n, offset=base)
        if np.array_equal(values != 0, expected_present) and all(
                0x10000 <= int(values[i]) < 0x650000 for i in used):
            candidates.append(base)
    assert len(candidates) == 1, candidates
    table = candidates[0]
    assert struct.unpack_from('<I', d, primary + 0x34)[0] == predicate | 1
    selected = []
    for action in (hud_action - 1, hud_action):
        entry = struct.unpack_from('<I', d, table + 4 * action)[0] & ~1
        code = []
        for ins in md.disasm(d[entry:entry + 64], entry):
            code.append(f'{ins.address:#x}: {ins.mnemonic} {ins.op_str}')
            if ins.mnemonic == 'pop' and 'pc' in ins.op_str:
                break
        selected.append({'id': action, 'entry': hex(entry), 'instructions': code})
    hud = chart.state('TS_Navi_Switch.r.HUD')
    native_transitions = []
    for t in transitions:
        if hud in t['tgt'] and hud_action in t['act']:
            native_transitions.append({
                'transition': t['k'], 'actions': t['act'],
                **{key: [chart.names_states[i] for i in t[key]] for key in ('req', 'forb', 'tgt')},
            })
    signal = struct.unpack_from('<I', d, 0x415220)[0] if family.startswith('high') else 0x216
    assert signal == (0x22c if family.startswith('high') else 0x216)
    result[family] = dict(publisher_signal=hex(signal),
        source=str(path), sha256=expected, resource_predicate=hex(predicate),
        resource_predicate_bytes=d[predicate:predicate + 20].hex(),
        resource_predicate_instructions=[f'{i.address:#x}: {i.mnemonic} {i.op_str}'
                                         for i in md.disasm(d[predicate:predicate + 20], predicate)],
        guidance_primary_table=hex(primary), action_table=hex(table),
        action_count=n, referenced_actions=len(used), transition_count=len(transitions),
        actions=selected, hud_transitions=native_transitions,
    )
result['scope'] = ('Original exact binaries, no execution or edits. Resource admission is separate '
                   'from the following model predicate. High/RR request actions are compared to '
                   'Mid structurally, not transplanted into Supra. This does not prove a Supra external producer.')
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: {x: v[x] for x in ('action_table', 'resource_predicate', 'referenced_actions')}
                  for k, v in result.items() if isinstance(v, dict)}, indent=2))
