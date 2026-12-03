#!/usr/bin/env python3
"""Execute exact Mid predicate/RLE decoder with only its allocator substituted."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from PIL import Image
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
from hg_bitmap import descriptor, decode_body

MID_SHA256 = '9cd48479fd3f7d008252000c5dcb4b39c5f07f3457b53c2b0a8747cf46b30b7e'


def verify(path, pixel_order='ABGR'):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != MID_SHA256:
        raise ValueError('Requires exact Mid005_012_002 application image')
    app = data[0x398f000:0x398f000 + 0x850000]
    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    u.mem_map(0x10000, 0x900000)
    u.mem_write(0x10000, app[0x10000:])
    u.mem_map(0x2000000, 0x1000000)
    stop, stack, source, output = 0x2fff000, 0x2ffe000, 0x2100000, 0x2200000
    allocations = []
    def hook(cpu, address, size, _):
        if address == stop:
            cpu.emu_stop()
        elif address == 0x1f0318:
            count = cpu.reg_read(UC_ARM_REG_R0)
            if count > 0x200000:
                raise ValueError('Unexpected decoder allocation')
            allocations.append(count)
            cpu.mem_write(output, b'\xCC' * (count + 16))
            cpu.reg_write(UC_ARM_REG_R0, output)
            cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE, hook)
    def call(pc, *args):
        u.reg_write(UC_ARM_REG_SP, stack)
        u.reg_write(UC_ARM_REG_LR, stop | 1)
        for reg, value in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3), args):
            u.reg_write(reg, value)
        u.emu_start(pc | 1, stop, count=30000000)
        assert u.reg_read(UC_ARM_REG_PC) == stop
        return u.reg_read(UC_ARM_REG_R0)
    accepted = [kind for kind in range(256) if call(0x42f8e, 0, kind)]
    assert accepted == [1, 2, 3, 7, 11]
    cases = []
    for width, height, mode in ((277, 160, 'red'), (408, 132, 'gradient'), (460, 237, 'mixed')):
        image = Image.new('RGBA', (width, height), (255, 0, 0, 255))
        if mode != 'red':
            image.putdata([((x * 7) % 256, (y * 13) % 256, (x + y) % 256, 255)
                           if mode == 'gradient' or x % 11 else (0, 0, 0, 0)
                           for y in range(height) for x in range(width)])
        body = descriptor(image, 0x0b000000, pixel_order=pixel_order)
        handle, rid, w, h, encoded = decode_body(body)
        assert (handle, rid, w, h) == (200, 0x0b000000, width, height)
        u.mem_write(source, encoded)
        u.mem_write(stack, struct.pack('<II', 1, source))
        result = call(0x1f0940, width, height, len(encoded), 0)
        assert result == output
        actual = bytes(u.mem_read(output, width * height * 4))
        native_order = 'RGBA' if pixel_order == 'ABGR' else 'BGRA'
        expected = image.tobytes('raw', native_order)
        assert actual == expected
        assert bytes(u.mem_read(output + len(expected), 16)) == b'\xCC' * 16
        cases.append(dict(size=[width, height], mode=mode, wire_pixel_order=pixel_order,
                          native_pixel_order=native_order, wire_bytes=len(body),
                          encoded_bytes=len(encoded), pixels_equal=True,
                          output_sha256=hashlib.sha256(actual).hexdigest()))
    return dict(mid_full_sha256=hashlib.sha256(data).hexdigest(),
                accepted_resource_types=accepted, cases=cases, allocations=allocations,
                scope='Native resource predicate and RLE32 decoder executed. Only decoder allocator substituted. Envelope schema independently read back; external parser/ownership/consumer/render/cleanup are not proved by this bounded check.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--firmware', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--pixel-order', choices=['ABGR', 'ARGB'], default='ABGR')
    args = parser.parse_args()
    result = verify(args.firmware, args.pixel_order)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
