#!/usr/bin/env python3
"""Replay the native list commit callback; publication is an observed boundary.

No sockets, firmware edits or vehicle commands. Local event numbers are not
wire commands. The downstream dispatcher and physical renderer do not execute.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_hud_perf_numeric_008 import Numeric, OBJECT, STATE, INPUT, STRIDE
from verify_hud_asset_package_008 import SHA, WIDTH, HEIGHT
from verify_hud_perf_bitmap_008 import render
from ric_rle32 import encode_bgra


class Commit(Numeric):
    def __init__(self, code):
        super().__init__(code)
        self.events = []

    def hook(self, uc, address, size, data):
        if address in (0x191178, 0x19117c):
            pointer, event = uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)
            self.events.append({'event': hex(event), 'pointer': hex(pointer),
                                'word': hex(self.word(pointer)), 'entry': hex(address)})
        elif address not in (0x3a8580, 0x3a8698):
            return super().hook(uc, address, size, data)
        self.intercepts[hex(address)] += 1
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact receiver008 image')
    n = Commit(code)
    # The containing aggregator embeds the cache object at +0x14.
    aggregator = OBJECT - 0x14
    n.words(OBJECT + 0x1917c0, STATE, 0x4600000)
    for state in (STATE, 0x4600000):
        for i in range(10):
            n.words(state + 0x1c0 + i * STRIDE, 0xffffffff)
    cases = []
    for variant in (0, 1):
        payload = encode_bgra(render(variant).tobytes('raw', 'BGRA'))
        n.u.mem_write(INPUT, payload)
        n.words(0x31fe000, HEIGHT, INPUT)
        n.call(0x2b2f11, OBJECT, 0x01000008, len(payload), WIDTH)
        for label, event, data, dirty in (
                ('wrong_event', 0x190, 1, 1),
                ('null_event_data', 0x191, 0, 1),
                ('clean_aggregator', 0x191, 1, 0),
                ('commit', 0x191, 1, 1)):
            n.u.mem_write(aggregator, dirty.to_bytes(2, 'little'))
            before = [n.word(OBJECT + 0x1917c0), n.word(OBJECT + 0x1917c4)]
            n.events.clear()
            n.call(0x2b0b2b, aggregator, event, data)
            after = [n.word(OBJECT + 0x1917c0), n.word(OBJECT + 0x1917c4)]
            if label == 'commit':
                assert after == before[::-1]
                assert bytes(n.u.mem_read(aggregator, 2)) == b'\0\0'
                published = [e for e in n.events if e['event'] == '0x18f']
                assert len(published) == 1 and published[0]['word'] == hex(OBJECT)
                cached = n.call(0x2b365f, OBJECT, 0x01000008)[0]
                assert cached
                assert bytes(n.u.mem_read(cached + 12, len(payload))) == payload
            else:
                assert after == before and not n.events
            cases.append({'variant': 'AB'[variant], 'case': label,
                          'swapped': after == before[::-1], 'events': list(n.events)})
    return {'passed': True, 'image_sha256': SHA, 'cases': cases,
            'native_callback': '0x2b0b2a', 'native_swap': '0x2b211c',
            'intercepts': dict(n.intercepts), 'car_ready': False,
            'limits': 'Synthetic aggregation object, admitted data state and two initially empty caches. Native callback conditions, pointer swap, payload lookup and dirty-flag clearing execute. OS mutex and local publication endpoints are intercepted. The 0x191 event is called locally, not derived from an external request. No downstream dispatch, TestBmp selection, GPU or vehicle execution. Event numbers are not commands to send.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(verify(args.image), indent=2) + '\n')
    print('PASS: native commit gates, A/B swap and cache-pointer publication boundary.')
