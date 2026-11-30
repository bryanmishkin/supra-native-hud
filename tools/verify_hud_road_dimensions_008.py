#!/usr/bin/env python3
"""Run the native road-image dimension stores on synthetic metadata.

This is a local instruction-level check, not external selection or rendering.
It does not modify firmware, contact the car, or substitute a wider widget.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
                              UC_ARM_REG_R2, UC_ARM_REG_SP)

SHA = '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact receiver008 image')
    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    u.mem_map(0x10000, (len(code) + 4095) & ~4095)
    u.mem_write(0x10000, code)
    u.mem_map(0x3000000, 0x10000)
    stack, metadata, destination = 0x3008000, 0x3001000, 0x3002000
    cases = []
    for width, height in ((150, 36), (204, 132), (255, 132), (256, 132), (408, 132)):
        u.mem_write(destination, bytes([0xA5]) * 16)
        u.reg_write(UC_ARM_REG_SP, stack)
        u.reg_write(UC_ARM_REG_R0, destination)
        u.mem_write(metadata, struct.pack('<HH', width, height))
        u.mem_write(stack + 0x30, struct.pack('<I', metadata))
        u.mem_write(stack + 0x20, bytes(4))
        u.mem_write(stack + 0x1c, bytes(4))
        u.emu_start(0x2dbf57, 0x2dbf60, count=8)
        assert u.reg_read(UC_ARM_REG_PC) == 0x2dbf60
        u.mem_write(stack + 0x30, struct.pack('<I', metadata + 2))
        u.emu_start(0x2dbf87, 0x2dbf8c, count=8)
        assert u.reg_read(UC_ARM_REG_PC) == 0x2dbf8c
        result = bytes(u.mem_read(destination, 16))
        assert result == bytes((width & 255, height & 255)) + bytes([0xA5]) * 14
        cases.append({'input': [width, height], 'stored': list(result[:2]),
                      'adjacent_bytes_preserved': True})
    gates = []
    # Synthetic capacities isolate the native branch decisions. They are not
    # assertions about any actual scene's configured width or height.
    for width, height, max_width, max_height in (
            (150, 36, 150, 36), (204, 132, 230, 36),
            (204, 36, 150, 36), (204, 132, 230, 132)):
        u.reg_write(UC_ARM_REG_SP, stack)
        u.reg_write(UC_ARM_REG_R0, width)
        u.mem_write(stack + 0x30, bytes(4))  # no second image in this row
        u.mem_write(stack + 0x44, struct.pack('<I', max_width))
        u.emu_start(0x267fed, 0, count=6)
        width_pass = u.reg_read(UC_ARM_REG_PC) == 0x267ffa
        assert u.reg_read(UC_ARM_REG_PC) in (0x267ffa, 0x2681f8)
        u.reg_write(UC_ARM_REG_R1, height)
        u.reg_write(UC_ARM_REG_R2, max_height)
        u.emu_start(0x26804b, 0, count=2)
        height_pass = u.reg_read(UC_ARM_REG_PC) == 0x26806a
        assert u.reg_read(UC_ARM_REG_PC) in (0x26806a, 0x26804e)
        assert width_pass == (width <= max_width)
        assert height_pass == (height <= max_height)
        gates.append({'input': [width, height],
                      'synthetic_row_capacity': [max_width, max_height],
                      'width_pass': width_pass, 'height_pass': height_pass})
    return {'passed': True, 'image_sha256': SHA, 'cases': cases, 'gates': gates,
            'instruction_hooks': 0, 'car_ready': False,
            'scope': 'Native dimension loads/stores with synthetic metadata. '
                     'The road-image aggregator narrows both axes to one byte. '
                     'Native width and height branches use synthetic row capacities. '
                     'No external ingress, widget placement, or rendering is proved.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.write_text(json.dumps(verify(a.image), indent=2) + '\n')
    print('PASS: native road-image dimension narrowing; no rendering claim.')
