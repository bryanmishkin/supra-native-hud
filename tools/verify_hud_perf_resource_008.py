#!/usr/bin/env python3
"""Offline exact-008 resource-handler proof. No network or vehicle operations.

Executes upload/lookup/removal with synthetic pre-admitted service state. This
is not proof of the network deserializer, display binding, or warning priority.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native, SHA
from verify_hud_perf_bitmap_008 import render
from ric_rle32 import encode_bgra

SERVICE, APP, CONTROLLER = 0x3009000, 0x3010000, 0x4000000
ARGS, SOURCE = 0x300a000, 0x4400000
IMAGE_ID, NEIGHBOR_ID = 0x01000008, 0x01000009

class Resource(Native):
    def hook(self, uc, address, size, data):
        if address == 0x2de392:
            self.intercepts['logging'] += 1
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        else:
            super().hook(uc, address, size, data)


def verify(image, output):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact 008 input')
    n = Resource(code)
    word = lambda address: struct.unpack_from('<I', code, address-0x10000)[0]
    stride, source_offset = word(0x2bf800), word(0x2bc7ac)
    n.words(APP, 0x619cc0)
    n.words(APP+0x110, 0x3020000, CONTROLLER)
    n.words(CONTROLLER, 0x61af38)
    n.u.mem_write(SERVICE+0x58, b'\1')
    n.words(SERVICE+0x5c, 200, APP)
    n.words(SERVICE+0x68, 0x3030000)
    for i in range(10):
        n.words(CONTROLLER+0x49c+i*stride+0x1c, 0x14000)
    n.words(ARGS, 200, IMAGE_ID, 1)

    def upload(resource, payload, handle=200):
        n.words(ARGS, handle, resource, 1)
        n.words(SOURCE+0x20, len(payload))
        n.u.mem_write(SOURCE+0x24, payload)
        n.words(0x31fe000, SOURCE-source_offset)
        return n.call(0x1a9be3, SERVICE, ARGS, ARGS+4, ARGS+8)[0]

    def lookup(resource):
        return n.call(0x2beec9, CONTROLLER, resource)[0]

    def remove(resource, handle=200):
        n.words(ARGS, handle, resource)
        return n.call(0x1a9ecd, SERVICE, ARGS, ARGS+4)[0]

    def stored(resource):
        slot = lookup(resource)
        assert slot
        return bytes(n.u.mem_read(slot+0x20, n.word(slot+0x18)))

    # Independently retained adjacent resource must survive replacement/removal.
    sentinel = b'neighbor-resource-fixture'
    assert upload(NEIGHBOR_ID, sentinel) == 0
    cases = []
    for variant in (0, 1):
        pixels = render(variant).tobytes('raw', 'BGRA')
        encoded = encode_bgra(pixels)
        assert upload(IMAGE_ID, encoded) == 0
        assert stored(IMAGE_ID) == encoded
        assert stored(NEIGHBOR_ID) == sentinel
        (output/f'perf-{variant}.rle32').write_bytes(encoded)
        cases.append(dict(variant='AB'[variant], encoded_bytes=len(encoded),
                          encoded_sha256=hashlib.sha256(encoded).hexdigest(),
                          registry_bytes_exact=True))
    # B replaces A through this resource handler; downstream list cache behavior
    # is separately proved and must not be inferred from this registry result.
    assert upload(IMAGE_ID, b'wrong-session', handle=201) == 0x21
    assert stored(IMAGE_ID) == encoded
    assert remove(IMAGE_ID, handle=201) == 0x21
    assert stored(IMAGE_ID) == encoded
    assert remove(IMAGE_ID) == 0
    assert lookup(IMAGE_ID) == 0 and stored(NEIGHBOR_ID) == sentinel
    assert remove(IMAGE_ID) != 0
    assert upload(IMAGE_ID, encoded) == 0 and stored(IMAGE_ID) == encoded
    assert remove(IMAGE_ID) == 0 and remove(NEIGHBOR_ID) == 0
    assert lookup(IMAGE_ID) == lookup(NEIGHBOR_ID) == 0
    report = dict(passed=True, image_sha256=SHA, cases=cases,
                  upload_handler='0x1a9be2', removal_handler='0x1a9ecc',
                  native_same_id_replacement=True, wrong_handle_rejected=True,
                  neighbor_preserved=True, removed_id_reusable=True,
                  intercepts=dict(n.intercepts), car_ready=False,
                  limits='Synthetic pre-admitted service handle200, application/controller pointers, empty registry and 81920-byte slot capacities. Native application lookup, resource validation, slot selection, metadata conversion, payload copy, publication into registry, lookup and per-ID removal execute. OS TLS and logging modeled. Source is a decoded request structure, not a network packet. No external deserializer, client ownership admission, image dimension admission, downstream cache refresh, windshield widget selection, GPU or warning coexistence is proved. Resource IDs are synthetic fixtures, not allocated live IDs. No vehicle contact or installed V1 change.')
    (output/'native-perf-resource-report.json').write_text(json.dumps(report, indent=2)+'\n')
    return report

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    verify(a.image, a.output)
    print('PASS: native resource upload A/B, replacement, wrong-handle rejection, per-ID removal and neighbor preservation; windshield selection unproved.')
