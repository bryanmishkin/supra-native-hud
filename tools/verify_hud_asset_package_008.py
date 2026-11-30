#!/usr/bin/env python3
"""Offline native asset registration, lookup, decompression and removal on receiver008.

Generates original synthetic packages. No network operations, vehicle writes,
firmware patching, or claim that an external package-upload endpoint exists.
"""
import argparse
import hashlib
import json
import struct
import zlib
from collections import Counter
from pathlib import Path

from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC
SHA = '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'

NAME = b'Imports#hud#hud_TestBmp#offline_uploaded_probe'
WIDTH, HEIGHT = 408, 132


def make_package(variant, pixels=None):
    """Minimal 26-kind package with one original, compressed RGBA bitmap."""
    pixels = bytes(v for y in range(HEIGHT) for x in range(WIDTH)
                   for v in ((32 if (x < WIDTH // 2) ^ bool(variant) else 0),
                             (32 if y < HEIGHT // 2 else 0),
                             (32 if (x // 16 + y // 16) % 2 else 0), 255)) if pixels is None else bytes(pixels)
    if len(pixels) != WIDTH * HEIGHT * 4:
        raise ValueError("Expected exactly 408 x 132 RGBA bytes")
    # The nine fields match the decoded factory RGBA bitmap header structure.
    raw = struct.pack('<9I', 44, WIDTH, HEIGHT, 1, 0, 1, 0xffffffff, 0, len(pixels)) + pixels
    compressed = zlib.compress(raw)
    package = bytearray(0x1000)

    def put(offset, *values):
        struct.pack_into('<' + 'I' * len(values), package, offset, *values)

    put(0, 0x51ce, 0x1000 + 12 + len(compressed))
    put(0x58, 0x220, 0x500, 0x600, 0x600, 6, 6, 6, 6, 0, 26)
    put(0x220, len(NAME) + 1, 1)
    package[0x228:0x228 + len(NAME) + 1] = NAME + b'\0'
    put(0x300, 12, 0, 0)
    for kind in range(26):
        put(0x80 + 16 * kind, 7 if kind == 3 else 0,
            0x400 if kind == 3 else 0x300, 0x1000, 0)
    put(0x400, 32, 1, len(raw))
    put(0x40c, 6, 0xffffffff, 0xffffffff, 0, len(raw))
    package += struct.pack('<3I', 12 + len(compressed), 7, 6) + compressed
    return bytes(package), raw, pixels


class Native:
    def __init__(self, code):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        self.u.mem_map(0x10000, (len(code) + 4095) & ~4095)
        self.u.mem_write(0x10000, code)
        self.u.mem_map(0xc60000, 0x300000)
        self.u.mem_map(0x2900000, 0x100000)
        self.u.mem_map(0x3000000, 0x2000000)
        self.heap = 0x3200000
        self.intercepts = Counter()
        self.frees = []
        # Empty initialized singletons. No factory named bitmap cache is seeded.
        self.words(0x29ced28, 1)
        self.words(0x29ceaec, 1)
        self.u.mem_write(0x29ce6c4, b'\1')
        self.words(0x29ceac0, 1)
        self.u.hook_add(UC_HOOK_CODE, self.hook)

    def words(self, address, *values):
        self.u.mem_write(address, struct.pack('<' + 'I' * len(values), *values))

    def word(self, address):
        return struct.unpack('<I', self.u.mem_read(address, 4))[0]

    def hook(self, uc, address, size, data):
        alloc = {0x138640, 0x392cf8, 0x1386b4, 0x39627c}
        frees = {0x13866c, 0x396390, 0x1386f8, 0x138714}
        # 2e9bc4/2eacc4 notify downstream UI consumers; those consumers are absent.
        noops = frees | {0x138754, 0x1289e, 0x2eb3f4, 0x2ec4f4, 0x384db4, 0x384df0}
        if address not in alloc | noops | {0x3918b8}:
            return
        self.intercepts[hex(address)] += 1
        if address in alloc:
            count = uc.reg_read(UC_ARM_REG_R0)
            if address == 0x1386b4:
                count *= uc.reg_read(UC_ARM_REG_R1)
            assert 0 <= count <= 0x100000, 'unexpected allocation'
            pointer = self.heap
            self.heap += max(16, (count + 15) & ~15)
            assert self.heap < 0x3e00000, 'bounded heap exhausted'
            uc.reg_write(UC_ARM_REG_R0, pointer)
        elif address == 0x3918b8:
            uc.reg_write(UC_ARM_REG_R0, 0x3005000)  # synthetic TLS/exception state
        elif address in frees:
            self.frees.append(uc.reg_read(UC_ARM_REG_R0))
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def call(self, entry, *args):
        for reg, value in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3), args):
            self.u.reg_write(reg, value)
        self.u.reg_write(UC_ARM_REG_SP, 0x31fe000)
        self.u.reg_write(UC_ARM_REG_LR, 0x31ff000)
        try:
            self.u.emu_start(entry, 0x31ff000, count=5000000)
        except UcError as exc:
            raise RuntimeError(f'native execution failed at {self.u.reg_read(UC_ARM_REG_PC):#x}') from exc
        assert self.u.reg_read(UC_ARM_REG_PC) == 0x31ff000, 'instruction bound exceeded'
        return self.u.reg_read(UC_ARM_REG_R0), self.u.reg_read(UC_ARM_REG_R1)


def verify(image, output):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('requires exact receiver008 image; 004 addresses are not accepted')
    n = Native(code)
    manager, owner, name = 0xd12a80, 0x3009000, 0x3003000
    n.words(0xd0e368, 1)
    n.words(manager, 0, owner, 0, 8, 0x300a000)  # native validation flags=0
    n.u.mem_write(name, NAME + b'\0')
    cases = []
    packages = []
    for variant in (0, 1):
        package, raw, pixels = make_package(variant)
        stream, address = 0x3001000 + variant * 0x100, 0x4000000 + variant * 0x100000
        n.u.mem_write(address, package)
        n.call(0x2fa718, stream, address)  # native memory-stream constructor
        packages.append((stream, raw, pixels))
        (output / f'custom-{variant}.ce51').write_bytes(package)
        (output / f'custom-{variant}.rgba').write_bytes(pixels)
        cases.append({'variant': variant, 'package_bytes': len(package),
                      'package_sha256': hashlib.sha256(package).hexdigest(),
                      'rgba_sha256': hashlib.sha256(pixels).hexdigest()})

    def lookup(expected):
        payload, descriptor = n.call(0x2e5b10, manager, 3, name)
        if expected is None:
            assert (payload, descriptor) == (0, 0)
        else:
            assert payload and descriptor
            # Payload = 12-byte package record prefix, then 36-byte bitmap header.
            assert bytes(n.u.mem_read(payload + 12, len(expected))) == expected
        return payload, descriptor

    lookup(None)
    n.call(0x2e5bf8, manager, owner + 4, packages[0][0])
    assert n.word(manager + 8) == 0  # wrong owner cannot register
    for index, (stream, raw, pixels) in enumerate(packages):
        n.call(0x2e5bf8, manager, owner, stream)
        assert n.word(manager + 8) == index + 1
        lookup(packages[0][1])  # first registered package wins, including duplicate name
    n.call(0x2e5c88, manager, owner + 4, packages[0][0])
    assert n.word(manager + 8) == 2
    lookup(packages[0][1])
    n.call(0x2e5c88, manager, owner, packages[0][0])
    assert n.word(manager + 8) == 1
    lookup(packages[1][1])
    n.call(0x2e5c88, manager, owner, packages[1][0])
    assert n.word(manager + 8) == 0
    lookup(None)
    assert n.intercepts['0x2eb3f4'] == 4  # two registrations and two removals
    # Separate terminal probe: the actual named-provider getter must deliver the
    # custom decoded payload to the bitmap-construction boundary. Stop there;
    # GPU initialization and provider-cache cleanup are deliberately not claimed.
    n.call(0x2e5bf8, manager, owner, packages[0][0])
    provider = 0x29ce6c8
    n.words(provider + 0x1c, 0xabf634)
    n.words(provider + 0x98, 3, manager)
    for reg, value in ((UC_ARM_REG_R0, provider), (UC_ARM_REG_R1, name),
                       (UC_ARM_REG_SP, 0x31fe000), (UC_ARM_REG_LR, 0x31ff000)):
        n.u.reg_write(reg, value)
    n.u.emu_start(0x2e9de4, 0x2ed480, count=5000000)
    assert n.u.reg_read(UC_ARM_REG_PC) == 0x2ed480
    constructor_args = n.u.reg_read(UC_ARM_REG_R0)
    payload = n.word(constructor_args + 8)
    assert bytes(n.u.mem_read(payload + 12, len(packages[0][1]))) == packages[0][1]
    report = dict(passed=True, image_sha256=SHA, dimensions=[WIDTH, HEIGHT],
                  native_validation_flags=0, synthetic_name=NAME.decode(), packages=cases,
                  native_registration=True, native_package_parsing=True,
                  native_name_resolution=True, native_zlib_decompression=True,
                  decoded_bytes_exact=True, native_provider_to_bitmap_constructor=True,
                  provider_entry='0x2e9de4', stopped_before_bitmap_constructor='0x2ed480', wrong_owner_registration_rejected=True,
                  wrong_owner_removal_rejected=True, duplicate_priority='first registered wins',
                  native_removal_then_missing=True, intercepted_calls=dict(n.intercepts),
                  frees_intercepted=len(n.frees),
                  limits='Receiver008 package only; this is not installed-byte authentication. Synthetic memory-stream and owner, empty singleton state, zero metadata. OS allocation/free/TLS/mutex and downstream provider notifications intercepted. No parser, resolver, stream-read, zlib or owner-check stubs; no firmware instruction patches. No GPU/brush construction, warning ownership, Ethernet transport, installed-byte equality or externally reachable package upload proven. CE51 files are offline fixtures, NOT car payloads. Appending a duplicate name does not override an earlier factory package.')
    (output / 'native-package-report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    verify(args.image, args.output)
    print('PASS: native custom package registration, exact decompression, priority, owner guards and removal; offline only')
