#!/usr/bin/env python3
"""Exercise three dynamic-event wrappers through their observed native callers.

Offline synthetic inputs only. Transport, queue operations and two unrelated
flag side effects are intercepted. No external selection or rendering proof.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native, SHA

INPUT = 0x3001000
FLAG_EVENTS = [0x23c, 0x22a, 0x229, 0x232, 0x237,
               0x234, 0x236, 0x235, 0x231, 0x233]


class Replay(Native):
    def __init__(self, code):
        self.events = []
        super().__init__(code)

    def hook(self, uc, address, size, data):
        if address in (0x191178, 0x19117c):
            pointer = uc.reg_read(UC_ARM_REG_R0)
            event = uc.reg_read(UC_ARM_REG_R1)
            width = 4 if address == 0x19117c else 1
            self.events.append(dict(event=event,
                                    value=int.from_bytes(uc.mem_read(pointer, width), 'little')))
        elif address == 0x2dcf62:  # synthetic nonempty queue
            uc.reg_write(UC_ARM_REG_R0, 0)
        elif address == 0x2dcf80:  # synthetic queue's current payload
            uc.reg_write(UC_ARM_REG_R0, 0x12345678)
        elif address not in (0x2dcf58, 0x2ce88c, 0x3a8580, 0x3a8698):
            return super().hook(uc, address, size, data)
        self.intercepts[hex(address)] += 1
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))


def verify(path):
    code = path.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact 008 main image')
    cases = []
    for fill in (0, 255):
        n = Replay(code)
        n.u.mem_write(INPUT, bytes([fill]) * 64)
        n.call(0x2ce7af, 1, INPUT)
        assert n.events == [dict(event=e, value=int(bool(fill))) for e in FLAG_EVENTS]
        cases.append(dict(kind='flag_callers', fill=fill, events=n.events,
                          intercepts=dict(n.intercepts)))
    for flags, expected in [(1, [0x1c1]), (8, [0x1c0]), (9, [0x1c1, 0x1c0])]:
        n = Replay(code)
        n.u.mem_write(INPUT, bytes([flags]) + bytes(127))
        n.call(0x2dc645, INPUT, 0x1d1, 1)
        assert n.events == [dict(event=e, value=0x12345678) for e in expected]
        assert n.u.mem_read(INPUT, 1) == b'\0'
        cases.append(dict(kind='queue_callers', flags=flags, events=n.events,
                          intercepts=dict(n.intercepts)))
    return dict(image_sha256=SHA, passed=True, cases=cases, car_ready=False,
                limits='Only the observed direct callers of three dynamic-event '
                'wrappers execute with synthetic state. Publication delivery, '
                'queue operations, mutexes and unrelated side effects are '
                'intercepted. Does not exclude undiscovered indirect callers. '
                'No vehicle, external upload, selection or rendered output.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.write_text(json.dumps(verify(a.image), indent=2) + '\n')
    print('PASS: observed native callers publish fixed non-HUD-selection events.')
