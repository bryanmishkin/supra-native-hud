#!/usr/bin/env python3
"""Offline native gate-event publisher replay; no external interface proof."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_LR, UC_ARM_REG_PC
from verify_hud_asset_package_008 import Native, SHA


class Gate(Native):
    def __init__(self, code, setting, flag):
        self.code, self.setting, self.flag = code, setting, flag
        self.events = []
        super().__init__(code)

    def hook(self, uc, address, size, data):
        if address == 0x191184:
            event, pointer = uc.reg_read(UC_ARM_REG_R1), uc.reg_read(UC_ARM_REG_R0)
            assert struct.unpack_from('<H', self.code, 0x51cb5c + 2 * event - 0x10000)[0] == 1
            uc.mem_write(pointer, bytes([self.setting if event == 0x153 else self.flag]))
        elif address == 0x191178:
            self.events.append(dict(site=hex((uc.reg_read(UC_ARM_REG_LR) & ~1) - 4),
                                    event=hex(uc.reg_read(UC_ARM_REG_R1)),
                                    value=uc.mem_read(uc.reg_read(UC_ARM_REG_R0), 1)[0]))
        else:
            return super().hook(uc, address, size, data)
        self.intercepts[hex(address)] += 1
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))


def verify(path):
    code = path.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact 008 main image')
    cases = []
    for setting, flag in [(0, 0), (1, 1), (2, 1), (255, 255)]:
        n = Gate(code, setting, flag)
        n.call(0x2d0917)
        assert len(n.events) == (42 if setting >= 2 else 41)
        assert all(0x27f <= int(e['event'], 16) <= 0x2af for e in n.events)
        cases.append(dict(setting=setting, flag=flag, events=n.events,
                          intercepts=dict(n.intercepts)))
    return dict(passed=True, image_sha256=SHA, cases=cases, car_ready=False,
                limits='Native gate function with synthetic one-byte event reads '
                'and intercepted delivery. Four input states only; not every '
                'branch combination, external selection or rendered output.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.write_text(json.dumps(verify(a.image), indent=2) + '\n')
    print('PASS: four native gate cases publish only events in 0x27f..0x2af.')
