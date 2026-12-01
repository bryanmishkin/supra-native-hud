#!/usr/bin/env python3
"""Execute the stock008 speech HUD selector with synthetic inputs, offline.

Intercepts its downstream element transition helper; does not render pixels or
establish an external custom-image route. No firmware or vehicle writes.
"""
import argparse
import hashlib
import json
from pathlib import Path
from verify_hud_asset_package_008 import Native, SHA
from unicorn.arm_const import UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_LR


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Expected exact008 receiver image')

    class Lab(Native):
        def __init__(self):
            super().__init__(code)
            self.transitions = []

        def hook(self, u, address, size, data):
            if address == 0x24d86a:
                self.transitions.append({
                    'element': u.reg_read(UC_ARM_REG_R1),
                    'state': u.reg_read(UC_ARM_REG_R2),
                    'aux': u.reg_read(UC_ARM_REG_R3),
                    'duration': self.word(u.reg_read(UC_ARM_REG_SP)),
                })
                u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))
                return
            super().hook(u, address, size, data)

    rows = []
    for resource in [0x07000059, 0x0700005a, 0x0700005b, 0x0700005c,
                     0x01000008, 0x0300002c, 0xffffffff, 0]:
        n = Lab()
        n.call(0x24d68d, 0x3001000, resource)
        assert n.transitions
        assert all(0x5c <= t['element'] <= 0x61 for t in n.transitions)
        rows.append({'resource': hex(resource), 'transitions': n.transitions})
    expected = [
        [(92, 0), (93, 0), (94, 1), (97, 1)],
        [(92, 0), (93, 0), (94, 1), (96, 0), (97, 0)],
        [(92, 1), (93, 1), (94, 0), (95, 0), (97, 1)],
        [(92, 1), (93, 1), (94, 1), (97, 1)],
    ]
    for row, wanted in zip(rows, expected):
        assert [(t['element'], t['state']) for t in row['transitions']] == wanted
        assert all(t['duration'] == 1000 for t in row['transitions'])
    assert all(r['transitions'] == rows[4]['transitions'] for r in rows[5:])
    assert all(t['duration'] == 0 for t in rows[4]['transitions'])
    return {'passed': True, 'code_sha256': SHA, 'selector': '0x24d68c',
            'intercepted_helper': '0x24d86a', 'cases': rows,
            'limits': 'Synthetic local selector inputs and intercepted downstream transitions. No external transport, geometry, pixels or custom artwork attachment proven.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    report = verify(args.image)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'passed': report['passed'], 'cases': len(report['cases'])}))
