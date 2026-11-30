#!/usr/bin/env python3
"""Execute exact-008 list aggregation bitmap cache and RLE decoder on perf art.

Offline only. Does not substitute cache insertion for an external upload or
claim that a numeric resource is selectable by the named TestBmp widget.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native, SHA, WIDTH, HEIGHT
from verify_hud_perf_bitmap_008 import render
from ric_rle32 import encode_bgra, decode_bgra

OBJECT, STATE, INPUT = 0x4000000, 0x4200000, 0x4400000
STRIDE = 0x14010


class Numeric(Native):
    def hook(self, uc, address, size, data):
        if address == 0x2d420c:
            count = uc.reg_read(UC_ARM_REG_R0)
            assert count == WIDTH * HEIGHT * 4
            pointer = self.heap
            self.heap += count + 16
            uc.mem_write(pointer, b'\xa5' * (count + 16))
            uc.reg_write(UC_ARM_REG_R0, pointer)
            self.intercepts['pixel_allocation'] += 1
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        elif address == 0x2de392:
            self.intercepts['logging'] += 1
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        else:
            super().hook(uc, address, size, data)


def verify(image, output):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact receiver008 image')
    n = Numeric(code)
    # Synthetic same-state read/write view. Actual getters still execute.
    n.words(OBJECT + 0x1917c0, STATE, STATE)
    for slot in range(10):
        n.words(STATE + 0x1c0 + slot * STRIDE, 0xffffffff)
    cases = []
    for variant in (0, 1):
        canonical = render(variant).tobytes('raw', 'BGRA')
        encoded = encode_bgra(canonical)
        assert len(encoded) <= 0x14000
        assert decode_bgra(encoded, WIDTH * HEIGHT) == canonical
        resource = 0x01000008 + variant
        n.u.mem_write(INPUT, encoded)
        n.words(0x31fe000, HEIGHT, INPUT)
        n.call(0x2b2f11, OBJECT, resource, len(encoded), WIDTH)
        cached, _ = n.call(0x2b365f, OBJECT, resource)
        assert cached == STATE + 0x1c0 + variant * STRIDE
        assert n.word(cached) == resource and n.word(cached + 4) == len(encoded)
        assert bytes(n.u.mem_read(cached + 8, 4)) == WIDTH.to_bytes(2, 'little') + HEIGHT.to_bytes(2, 'little')
        assert bytes(n.u.mem_read(cached + 12, len(encoded))) == encoded
        n.words(0x31fe000, 1, cached + 12)
        pixels, _ = n.call(0x2d4861, WIDTH, HEIGHT, len(encoded), 0)
        assert bytes(n.u.mem_read(pixels, len(canonical))) == canonical
        assert bytes(n.u.mem_read(pixels + len(canonical), 16)) == b'\xa5' * 16
        (output / f'perf-{variant}.rle32').write_bytes(encoded)
        (output / f'perf-{variant}.bgra').write_bytes(canonical)
        cases.append({'variant': 'AB'[variant], 'resource_id': hex(resource),
                      'dimensions': [WIDTH, HEIGHT], 'encoded_bytes': len(encoded),
                      'encoded_sha256': hashlib.sha256(encoded).hexdigest(),
                      'decoded_sha256': hashlib.sha256(canonical).hexdigest(),
                      'native_cache_bytes_exact': True, 'native_decoded_pixels_exact': True,
                      'output_guard_unchanged': True})
    # Existing ID is not replaced, even if a caller supplies different pixels.
    before = bytes(n.u.mem_read(STATE, 0x1c0 + 10 * STRIDE))
    n.words(0x31fe000, HEIGHT, INPUT)
    n.call(0x2b2f11, OBJECT, 0x01000008, len(encoded), WIDTH)
    after = bytearray(n.u.mem_read(STATE, len(before)))
    # Last requested ID is recorded independently of cache content.
    after[0x1b0:0x1b4] = before[0x1b0:0x1b4]
    assert bytes(after) == before
    # Size guard must reject an oversized image before reading its data.
    before = bytes(n.u.mem_read(STATE, len(before)))
    n.call(0x2b2f11, OBJECT, 0x01000007, 0x14001, WIDTH)
    assert bytes(n.u.mem_read(STATE, len(before))) == before
    # The factory list-state reset invalidates all ten cache identities. This
    # is a shared-state operation, NOT a proposed owned-resource car cleanup.
    n.call(0x2b3961, OBJECT)
    for slot in range(10):
        assert n.word(STATE + 0x1c0 + slot * STRIDE) == 0xffffffff
    for resource in (0x01000008, 0x01000009):
        assert n.call(0x2b365f, OBJECT, resource)[0] == 0
    # Now the same ID can carry B instead of A in this reset synthetic state.
    n.words(0x31fe000, HEIGHT, INPUT)
    n.call(0x2b2f11, OBJECT, 0x01000008, len(encoded), WIDTH)
    cached, _ = n.call(0x2b365f, OBJECT, 0x01000008)
    assert bytes(n.u.mem_read(cached + 12, len(encoded))) == encoded
    report = {'passed': True, 'image_sha256': SHA, 'cases': cases,
              'duplicate_id_keeps_first_cached_bytes': True,
              'over_81920_bytes_rejected_before_copy': True,
              'native_shared_list_reset_invalidates_all_ten_ids': True,
              'same_id_accepts_B_after_shared_reset': True,
              'intercepts': dict(n.intercepts),
              'limits': 'List aggregation cache, not the whole external resource registry. Synthetic empty ten-slot cache and identical read/write state pointers. Native insertion, lookup, memcpy, dimensions, shared-state reset and complete RLE decoding execute; pixel allocation and logging intercepted. Shared-state reset is not an owned-resource cleanup and must not be used as one. No network parser, session admission, commit swap, resource deletion, widget selection, GPU or car writes. Numeric cache IDs do not establish named TestBmp access. Canonical BGRA is decoder evidence, not an optically verified color mapping.'}
    (output / 'native-perf-numeric-report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    verify(a.image, a.output)
    print('PASS: full perf A/B numeric cache and native RLE decode; external selection remains separate.')
