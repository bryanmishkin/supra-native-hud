#!/usr/bin/env python3
"""Native debug-parser-to-viewer test with a registered original perf bitmap.

Offline only: proves whether this command can select that package, not that the
diagnostic shell is admitted over Ethernet in the car's current mode.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native, SHA, NAME, make_package
from verify_hud_ingress_boundaries_008 import HASHES
from verify_hud_perf_bitmap_008 import render


class Command(Native):
    def __init__(self, code):
        self.trace, self.effects = [], []
        super().__init__(code)

    def hook(self, uc, address, size, data):
        if address in (0x153ecc, 0x13d39c, 0x167a6, 0x154f4e, 0x156378):
            self.trace.append(hex(address))
        if address in (0x159dee, 0x153fd2, 0x153fa4, 0x154022, 0x394860):
            self.effects.append({'boundary': hex(address), 'arguments': [
                uc.reg_read(reg) for reg in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2)]})
            uc.reg_write(UC_ARM_REG_R0, 0)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
            return
        if address in (0x155690, 0x156214):
            raise AssertionError('Unexpected drawing boundary for a non-builtin name')
        super().hook(uc, address, size, data)


def verify(image, data, output):
    code, initialized = image.read_bytes(), data.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA or hashlib.sha256(initialized).hexdigest() != HASHES['data']:
        raise ValueError('Requires exact receiver008 code and initialized data')
    n = Command(code)
    n.u.mem_write(0xc60000, initialized)
    manager, owner, name, stream = 0xd12a80, 0x3009000, 0x3003000, 0x3001000
    n.words(0xd0e368, 1)
    n.words(manager, 0, owner, 0, 8, 0x300a000)
    n.u.mem_write(name, NAME + b'\0')
    package, raw, pixels = make_package(0, render(0).tobytes())
    n.u.mem_write(0x4000000, package)
    n.call(0x2fa718, stream, 0x4000000)
    n.call(0x2e5bf8, manager, owner, stream)
    ptr, _ = n.call(0x2e5b10, manager, 3, name)
    assert ptr and bytes(n.u.mem_read(ptr + 12, len(raw))) == raw

    def request(payload):
        n.u.mem_write(0x3010000, payload + b'\0')
        n.trace.clear()
        n.effects.clear()
        result = n.call(0x153ecd, len(payload), 0x3010000)[0]
        return {'request_hex': payload.hex(), 'return': result,
                'native_trace': list(n.trace), 'effects': list(n.effects)}

    opened = request(bytes.fromhex('3101fe60'))
    assert n.u.mem_read(0xd5cef4, 1) == b'\1'
    assert [x['boundary'] for x in opened['effects']] == ['0x153fa4']
    cases = []
    for arg in (NAME, b'/tmp/perf-0.png', b'0x01000008'):
        row = request(bytes.fromhex('3101fe61') + b'imgviewHUD ' + arg + b'\0')
        assert row['native_trace'] == ['0x153ecc', '0x13d39c', '0x167a6', '0x154f4e', '0x156378']
        assert row['effects'][-1] == {'boundary': '0x153fd2', 'arguments': [0, 0, 1]}
        assert n.word(manager + 8) == 1
        row['image_selection'] = 'rejected by native fixed-name resolver'
        cases.append(row)
    closed = request(bytes.fromhex('3102fe60'))
    assert n.u.mem_read(0xd5cef4, 1) == b'\0'
    assert [x['boundary'] for x in closed['effects']] == ['0x153fa4']
    n.call(0x2e5c88, manager, owner, stream)
    assert n.word(manager + 8) == 0 and n.call(0x2e5b10, manager, 3, name) == (0, 0)
    report = {'passed': True, 'image_sha256': SHA, 'data_sha256': HASHES['data'],
              'registered_perf_pixels_sha256': hashlib.sha256(pixels).hexdigest(),
              'native_registered_package_lookup_succeeded': True,
              'open': opened, 'command_cases': cases, 'close': closed,
              'owned_package_removed': True, 'custom_display_selected': False,
              'limits': 'Actual parser, tokenization, command registry, imgviewHUD handler and image resolver execute without entry bypasses between them. Registered package is a synthetic owned fixture. OS services, logging and response transmission intercepted. Deliberately begins at debug parser; outer ECU authorization/runtime-mode admission and network transport are not proved. No display/GPU calls reached and no car contact. A zero command return is not image-selection success; the command emits error arguments 0,0,1.'}
    output.write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--data', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    verify(a.image, a.data, a.output)
    print('PASS: registered perf bitmap remains unselectable through native imgviewHUD command; session/package cleanup passed.')
