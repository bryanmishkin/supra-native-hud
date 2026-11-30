#!/usr/bin/env python3
"""Offline destination gate replay; no network access or firmware changes.

The desired destination is synthetic. Acceptance here is a local notification,
not external selection, pixel transfer or windshield rendering.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native, SHA

OBJECT = 0x242aae0
INPUT = 0x3001000


class Replay(Native):
    def __init__(self, code, record):
        self.record = record
        self.notifications = []
        super().__init__(code)
        self.u.mem_map(0x2400000, 0x100000)

    def hook(self, uc, address, size, data):
        if address == 0x191184:
            assert uc.reg_read(UC_ARM_REG_R1) == 0x11f
            uc.mem_write(uc.reg_read(UC_ARM_REG_R0), self.record + bytes(120))
            self.intercepts['metadata_read'] += 1
        elif address == 0x19117c:
            event = uc.reg_read(UC_ARM_REG_R1)
            assert event == 0x2bd
            self.notifications.append(int.from_bytes(uc.mem_read(uc.reg_read(UC_ARM_REG_R0), 1), 'little'))
            self.intercepts['notification_recorded'] += 1
        elif address == 0x2de392:
            self.intercepts['logging'] += 1
        else:
            return super().hook(uc, address, size, data)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact receiver008 image')
    cases = []
    # Record contract independently constructed from field values. Configuration
    # and context vary independently, including the newly reported G30 HUD map.
    for desired in (1, 2):
        for plane in (0, 1):
            for configuration in (0, 1):
                for context in (0x0f000001, 0x00000fa1, 0x00000fa2):
                    record = bytearray(30)
                    record[:2] = (123).to_bytes(2, 'big')
                    record[4], record[5], record[7] = plane, configuration, 1
                    record[16:20] = context.to_bytes(4, 'big')
                    n = Replay(code, bytes(record))
                    n.u.mem_write(OBJECT, bytes((desired, 1)))
                    n.u.mem_write(INPUT, b'\0')
                    n.call(0x2b7efb, 0x11c, INPUT)
                    expected = [1] if desired == plane + 1 else []
                    assert n.notifications == expected
                    assert bytes(n.u.mem_read(OBJECT, 2)) == bytes((desired, 1))
                    assert bytes(n.u.mem_read(OBJECT + 8, 2)) == (123).to_bytes(2, 'little')
                    n.notifications.clear()
                    n.call(0x2b7efb, 0x11c, INPUT)
                    assert not n.notifications, 'duplicate picture should not notify'
                    cases.append(dict(desired=desired, plane=plane, configuration=configuration,
                                      context=hex(context), accepted=bool(expected),
                                      destination_unchanged=True, duplicate_suppressed=True,
                                      intercepts=dict(n.intercepts)))
    return dict(passed=True, image_sha256=SHA, cases=cases,
                limits='Native full metadata callback, counter check/update and plane comparison execute. Desired sink and ready state are synthetic. Metadata read, logging and notification publication are intercepted. No receiver code changes. No external command, physical video input, downstream notification consumer or GPU execution is proved. G30 header fields cannot establish Supra HUD selection.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    result = verify(a.image)
    a.output.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS: 24 metadata cases plus duplicate-frame checks; destination remains independently selected.')
