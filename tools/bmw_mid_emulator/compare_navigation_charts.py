"""Compare exact Mid and Supra navigation policy without editing either image."""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--root', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
root = a.root.resolve()
sys.path.insert(0, str(root / 'work/hmiemu-reference'))
from hmiemu.families.g30_high import statechart
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

mid_file = root / 'outputs/v3-bmw-mid-paired-2026-12-03/work/g30-mid/3318_full.bin'
supra_file = root / 'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
mid_full = mid_file.read_bytes()
assert hashlib.sha256(mid_full).hexdigest() == '9cd48479fd3f7d008252000c5dcb4b39c5f07f3457b53c2b0a8747cf46b30b7e', 'Requires retained exact Mid005_012_002'
mid = mid_full[0x398f000:0x4180000]
supra_bytes = supra_file.read_bytes()
assert hashlib.sha256(supra_bytes).hexdigest() == '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
supra = bytes(65536) + supra_bytes
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
reports = {}
for family, data, table in [('mid', mid, 0x5f6648), ('supra008', supra, 0x615314)]:
    # The generic parser only uses this string to locate the state-name list.
    # Its structure/transition validation still runs. No guest data is changed.
    statechart.SWITCH_KI = (b'TS_Navi_Switch.r.KI' if family == 'mid' else
                           b'Logic_NaviParentHUD.r.L.r1.NaviParentHUD_Off')
    chart = statechart.Chart(data)
    selected = []
    for t in chart.transitions():
        targets = [chart.names_states[n] for n in t['tgt']]
        capture = 1837 if family == 'mid' else 0x289
        if ('TS_Navi_Switch.r.HUD' not in targets and capture not in t['act']):
            continue
        decoded = dict(t)
        for key in ('req', 'forb', 'tgt'):
            decoded[key] = [chart.names_states[n] for n in t[key]]
        decoded['native_actions'] = []
        for action in t['act']:
            entry = struct.unpack_from('<I', data, table + action * 4)[0] & ~1
            instructions = [f'{i.address:#x}: {i.mnemonic} {i.op_str}'
                            for i in md.disasm(data[entry:entry + 36], entry)]
            decoded['native_actions'].append(dict(id=action, entry=hex(entry), instructions=instructions))
        selected.append(decoded)
    reports[family] = dict(
        image_sha256=hashlib.sha256(data).hexdigest(),
        index=hex(chart.ti), records=hex(chart.base), event_table=hex(chart.evt),
        transition_count=chart.n_trans, state_count=len(chart.names_states),
        relevant_states=[n for n in chart.names_states if any(k in n for k in
                         ('TS_Navi_Switch.', 'GS3_HUD', 'NaviParentHUD', 'PIPControl'))],
        named_consumer_present=b'PiPNaviHUD\0' in data,
        named_request_action_present=b'HmiNaviHg_DisplaySink_RequestHUD\0' in data,
        selected_transitions=selected)

reports['limits'] = ('This compares decoded transition structure and original action entries, '
                     'not just strings. Absence of this Mid policy/consumer in Supra does not '
                     'exclude another unnamed implementation or externally reachable path. '
                     'Mid signal22c and Supra signal1ee are build-specific; no values were transplanted.')
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(reports, indent=2) + '\n')
print(json.dumps({k: {n: v[n] for n in ('transition_count', 'state_count',
                    'named_consumer_present', 'named_request_action_present')}
                  for k, v in reports.items() if isinstance(v, dict)}, indent=2))
