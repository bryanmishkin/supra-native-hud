#!/usr/bin/env python3
"""Replay performance-image upload/removal message bodies through native 008.

No sockets. Stops after the native application callback, before response I/O.
Connection setup and application/controller objects are synthetic fixtures.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                              UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC)
from verify_hud_perf_resource_008 import Resource, SHA, SERVICE, APP, CONTROLLER
from verify_hud_perf_bitmap_008 import render
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra

FRAMEWORK, REQUEST, WIRE = 0x4500000, 0x4600000, 0x4700000
IMAGE_ID, NEIGHBOR_ID = 0x01000008, 0x01000009


def verify(image, output):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact 008 input')
    n = Resource(code)
    n.u.mem_map(0xf60000, 0x10a0000)
    word = lambda address: struct.unpack_from('<I', code, address-0x10000)[0]
    n.words(APP, 0x619cc0)
    n.words(APP+0x110, 0x3020000, CONTROLLER)
    n.words(CONTROLLER, 0x61af38)
    n.words(SERVICE, 0x51abcc)
    n.u.mem_write(SERVICE+0x58, b'\1')
    n.words(SERVICE+0x5c, 200, APP)
    n.words(SERVICE+0x68, 0x3030000)
    for i in range(10):
        n.words(CONTROLLER+0x49c+i*word(0x2bf800)+0x1c, 0x14000)
    # Two nonnull listener registrations satisfy the normal readiness check.
    # Only the primary listener is used by methods 3 and 8 in this fixture.
    n.words(0xf23a84, SERVICE, SERVICE)
    n.words(FRAMEWORK+0x88, 0x502b80)
    n.call(0x161e2b)  # Actual native request-union initialization.
    traces = []

    def message(method, body, label):
        n.u.mem_write(REQUEST, bytes(0x30))
        n.u.mem_write(WIRE, bytes(16)+body)
        n.u.mem_write(REQUEST, struct.pack('<HH', 0xb006, method))
        n.words(REQUEST+0xc, len(body)+8)
        n.words(REQUEST+0x18, WIRE, 16)
        end = {3:0x163d46, 8:0x165fbe}[method]
        for reg, value in ((UC_ARM_REG_R0, FRAMEWORK), (UC_ARM_REG_R1, REQUEST),
                           (UC_ARM_REG_R2, 0), (UC_ARM_REG_SP, 0x31fe000),
                           (UC_ARM_REG_LR, 0x31ff000)):
            n.u.reg_write(reg, value)
        n.u.emu_start(0x1634cb, end, count=5000000)
        assert n.u.reg_read(UC_ARM_REG_PC) == end
        assert n.u.mem_read(REQUEST+0x12, 1) == b'\0'
        assert n.word(REQUEST+0x1c) == len(body)+16
        result = n.u.reg_read(UC_ARM_REG_R0)
        (output/f'{label}.body').write_bytes(body)
        traces.append(dict(label=label, method=method, bytes=len(body),
                           sha256=hashlib.sha256(body).hexdigest(),
                           callback_success=bool(result), parser_consumed_exactly=True))
        return result

    def lookup(resource):
        return n.call(0x2beec9, CONTROLLER, resource)[0]

    def stored(resource):
        p = lookup(resource)
        assert p
        return bytes(n.u.mem_read(p+0x20, n.word(p+0x18)))

    neighbor = encode_bgra(render(0).tobytes('raw', 'BGRA'))
    assert message(3, encode_bitmap_body(200, NEIGHBOR_ID, 1, (408,132), neighbor), 'neighbor') == 1
    for variant in (0,1):
        encoded = encode_bgra(render(variant).tobytes('raw', 'BGRA'))
        assert message(3, encode_bitmap_body(200, IMAGE_ID, 1, (408,132), encoded), f'perf-{variant}') == 1
        assert stored(IMAGE_ID) == encoded and stored(NEIGHBOR_ID) == neighbor
        p = lookup(IMAGE_ID)
        assert n.word(p+0xc) == 2
        assert bytes(n.u.mem_read(p+0x14, 4)) == struct.pack('<HH',408,132)
    assert message(8, struct.pack('>II',200,IMAGE_ID), 'remove-perf') == 1
    assert lookup(IMAGE_ID) == 0 and stored(NEIGHBOR_ID) == neighbor
    assert message(3, encode_bitmap_body(200,IMAGE_ID,1,(408,132),encoded), 'reuse-perf') == 1
    assert stored(IMAGE_ID) == encoded
    assert message(8, struct.pack('>II',200,IMAGE_ID), 'remove-reused-perf') == 1
    assert message(8, struct.pack('>II',200,NEIGHBOR_ID), 'remove-neighbor') == 1
    assert lookup(IMAGE_ID) == lookup(NEIGHBOR_ID) == 0
    report = dict(passed=True, image_sha256=SHA, message_cases=traces,
                  native_dimensions_preserved=[408,132], native_A_B_payloads_exact=True,
                  native_per_id_cleanup=True, neighbor_preserved=True,
                  native_parser='0x1634ca', native_union_init='0x161e2a',
                  intercepts=dict(n.intercepts), car_ready=False,
                  limits='Native method dispatch, body parsing, variant parsing, callback dispatch, resource validation/copy/publication, and per-ID removal execute. Synthetic connection metadata, two nonnull listener registrations, admitted handle200, controller slots and OS TLS/logging. The 16-byte wire header is padding: outer TCP/SOME-IP framing and client admission are NOT executed. Execution stops immediately after application callback, before response construction/transmission. No transport ACK, renderer commit, downstream cache refresh, custom windshield selection, GPU output or warning coexistence. No network operations. Fixture IDs are not live allocations; no installed V1 change.')
    (output/'native-perf-message-report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    verify(a.image,a.output)
    print('PASS: native method-3 A/B body parsing and method-8 per-ID cleanup; windshield selection unproved.')
