#!/usr/bin/env python3
"""Offline numeric-cache publication with two distinct synthetic states.

Executes native insertion, lookup, pointer swap and write-state reset. Does
not establish external selection, frame scheduling or owned live cleanup.
"""
import argparse
import hashlib
import json
from pathlib import Path
from verify_hud_perf_numeric_008 import Numeric, OBJECT, STATE, INPUT, STRIDE
from verify_hud_asset_package_008 import SHA, WIDTH, HEIGHT
from verify_hud_perf_bitmap_008 import render
from ric_rle32 import encode_bgra


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact receiver008 image')
    n = Numeric(code)
    first, second = STATE, 0x4600000
    n.words(OBJECT + 0x1917c0, first, second)
    for state in (first, second):
        for slot in range(10):
            n.words(state + 0x1c0 + slot * STRIDE, 0xffffffff)
    resource = 0x01000008  # synthetic identity, not live ownership
    payloads = [encode_bgra(render(v).tobytes('raw', 'BGRA')) for v in (0, 1)]

    def insert(payload):
        n.u.mem_write(INPUT, payload)
        n.words(0x31fe000, HEIGHT, INPUT)
        n.call(0x2b2f11, OBJECT, resource, len(payload), WIDTH)

    def lookup():
        return n.call(0x2b365f, OBJECT, resource)[0]

    def assert_image(pointer, payload):
        assert n.word(pointer + 4) == len(payload)
        assert bytes(n.u.mem_read(pointer + 12, len(payload))) == payload

    insert(payloads[0])
    assert lookup() == 0
    n.call(0x2b211d, OBJECT)
    assert n.word(OBJECT + 0x1917c0) == second
    assert n.word(OBJECT + 0x1917c4) == first
    a = lookup()
    assert a == first + 0x1c0
    assert_image(a, payloads[0])
    insert(payloads[1])
    assert lookup() == a
    assert_image(a, payloads[0])
    n.call(0x2b211d, OBJECT)
    b = lookup()
    assert b == second + 0x1c0
    assert_image(b, payloads[1])
    # Reset only the inactive write state in this fixture. It is shared-state
    # reset, not an acceptable per-resource cleanup on a connected vehicle.
    n.call(0x2b3961, OBJECT)
    assert lookup() == b
    assert_image(b, payloads[1])
    for slot in range(10):
        assert n.word(first + 0x1c0 + slot * STRIDE) == 0xffffffff
    n.call(0x2b211d, OBJECT)
    assert lookup() == 0
    return {'passed': True, 'image_sha256': SHA,
            'insert_invisible_until_swap': True,
            'A_visible_after_first_swap': True,
            'same_id_B_staged_without_changing_visible_A': True,
            'B_visible_after_second_swap': True,
            'inactive_reset_preserves_visible_B': True,
            'empty_state_visible_after_third_swap': True,
            'intercepts': dict(n.intercepts),
            'limits': 'Two synthetic states; native functions explicitly called in this order. No proof of real frame scheduling, network admission, widget binding, GPU rendering or per-ID cleanup. Shared reset is not a proposed car command.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.image)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print('PASS: native two-state A/B publication; external widget selection remains separate.')
