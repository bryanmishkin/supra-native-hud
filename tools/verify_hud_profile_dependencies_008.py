#!/usr/bin/env python3
"""Execute exact008 coding-to-HUD-profile functions with synthetic data only."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

SHA = '1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'
POINTERS = (0xf1e4, 0xf1e8, 0xf1fc)
AREAS = (0x40000, 0x41000, 0x42000)


def verify(path):
    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != SHA:
        raise ValueError('Requires original exact008 function-processor image')
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(0, 0x80000)
    cpu.mem_map(0x1000000, (len(image) + 4095) & ~4095)
    cpu.mem_write(0x1000000, image)
    for pointer, area in zip(POINTERS, AREAS):
        cpu.mem_write(pointer, struct.pack('<I', area))
    cpu.mem_write(0x1d79c, struct.pack('<I', 2))

    def execute(entry, argument=0):
        cpu.reg_write(UC_ARM_REG_SP, 0x70000)
        cpu.reg_write(UC_ARM_REG_LR, 0x30001)
        cpu.reg_write(UC_ARM_REG_R0, argument)
        cpu.emu_start(entry | 1, 0x30000, count=10000)
        if cpu.reg_read(UC_ARM_REG_PC) != 0x30000:
            raise RuntimeError('Native function did not return')
        return cpu.reg_read(UC_ARM_REG_R0)

    def run(blocks):
        for area, block in zip(AREAS, blocks):
            cpu.mem_write(area, bytes(block))
        profile = execute(0x10eadb0)
        cpu.mem_write(0x4210, bytes(4))
        execute(0x10eaeb2, profile)
        published = struct.unpack('<I', cpu.mem_read(0x4210, 4))[0]
        return profile, published

    baseline = [bytearray(128) for _ in AREAS]
    baseline[1][0x1f] = 0x20
    base = run(baseline)
    changes = []
    cases = 0
    for index, pointer in enumerate(POINTERS):
        for offset in range(128):
            for bit in range(8):
                blocks = [bytearray(b) for b in baseline]
                blocks[index][offset] ^= 1 << bit
                result = run(blocks)
                cases += 1
                if result != base:
                    changes.append(dict(pointer=hex(pointer), offset=hex(offset), bit=bit,
                                        profile_xor=hex(result[0] ^ base[0]),
                                        published_xor=hex(result[1] ^ base[1])))
    type_cases = []
    for kind in range(16):
        blocks = [bytearray(b) for b in baseline]
        blocks[1][0x1f] = kind << 4
        profile, published = run(blocks)
        type_cases.append(dict(type_nibble=kind, profile=hex(profile), published=hex(published)))
    return dict(binary_sha256=SHA, entries=['0x10eadb0', '0x10eaeb2'],
                publication_store='0x4210', native_calls=2 * (1 + cases + len(type_cases)),
                hooks=[], single_bit_cases=cases, baseline_profile=hex(base[0]),
                baseline_published=hex(base[1]), changed_cases=changes, type_cases=type_cases,
                scope='Original native instructions, synthetic coding buffers and mode2; no firmware edits, network or vehicle access. Single-bit dependencies are local to this baseline, not exhaustive interactions. Does not prove any bit selects video or expands graphics. Pointer names do not assert coding-area numbering.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.image)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('single_bit_cases', 'native_calls', 'baseline_profile', 'baseline_published', 'changed_cases')}, indent=2))
