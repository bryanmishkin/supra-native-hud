#!/usr/bin/env python3
"""Hash-pinned, offline scene-loader follow-through; no vehicle transport.

Verifies inspected call edges and executes two native descriptor adapters
up to their stream constructor/registration boundaries. Does not expose an
external endpoint or treat internal pointers as wire-format resource IDs.
"""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native, SHA

EDGES = {
    0x195ab6: 0x1b1166, 0x195ac6: 0x1b1166,
    0x1b118c: 0x1b10ac, 0x1b10be: 0x1ac0fe,
    0x1ac138: 0x2eb3a4,
    0x2b7298: 0x1b2784, 0x2b72a2: 0x1b27bc,
    0x2b72ac: 0x1b27a0,
    0x1b2792: 0x1ac496, 0x1b27ae: 0x1ac3c2,
    0x1b27ca: 0x1ac42c,
    0x1ac400: 0x2fa030, 0x1ac46a: 0x2fa718,
    0x1ac424: 0x2e111c, 0x1ac48e: 0x2e111c,
}


class Adapter(Native):
    def __init__(self, code, boundary):
        self.boundary = boundary
        self.observed = None
        super().__init__(code)

    def hook(self, uc, address, size, data):
        if address == 0x3a4c4c:
            # OS exception-context setup: model the ordinary no-exception return.
            uc.reg_write(UC_ARM_REG_R0, 0)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
            return
        if address == self.boundary:
            self.observed = [uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)]
            # End this slice before constructing/loading the stream. Native
            # allocation/TLS fixtures are those of the existing package replay.
            uc.reg_write(UC_ARM_REG_PC, 0x31ff000)
            return
        super().hook(uc, address, size, data)


def verify(image):
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires the exact 008 main image')
    decoder = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    edges = []
    for caller, target in EDGES.items():
        insn = next(decoder.disasm(code[caller-0x10000:caller-0x10000+4], caller))
        if insn.mnemonic not in ('bl', 'blx') or int(insn.op_str.lstrip('#'), 16) != target:
            raise AssertionError(f'Unexpected instruction at {caller:#x}')
        edges.append({'call': hex(caller), 'target': hex(target), 'instruction': insn.mnemonic})

    cases = []
    # The local dispatcher passes descriptor type1 to the memory-stream
    # adapter, type2/3 to the path adapter, and type4 to an existing stream.
    # This type mapping is separate from RIC's resource-type namespace.
    for kind, entry, boundary in (
        ('file_path', 0x1ac3c3, 0x2fa030),
        ('memory_stream', 0x1ac42d, 0x2fa718),
    ):
        n = Adapter(code, boundary)
        owner, source = 0x3009000, 0x4000000
        n.u.mem_write(source, b'/offline/performance.ce51\0' if kind == 'file_path' else b'\xce\x51\0\0')
        n.call(entry, owner, source)
        assert n.observed and n.observed[1] == source
        assert n.observed[0] == 0x3200000
        cases.append({'kind': kind, 'entry': hex(entry & ~1),
                      'boundary': hex(boundary), 'source_pointer_preserved': True})

    modern_names = (b'ExternalBitmap', b'SetExternalBitmap', b'ExternalResourceManagerId',
                    b'FileSystemResourceManager', b'PlatformImageLoader')
    return {'passed': True, 'main_sha256': SHA, 'call_edges': edges,
            'native_adapter_cases': cases,
            'modern_feature_string_counts': {s.decode(): code.count(s) for s in modern_names},
            'external_selection_proved': False, 'car_ready': False,
            'limits': 'Two native adapter slices stop before stream construction. OS allocation, TLS and ordinary exception-context setup are modeled; source pointers and objects are synthetic. Static edges are individually verified, not a whole-program call graph. Absence of feature strings does not prove absent implementation. Scene-loading calls descend from the existing internal asset-list dispatcher; this does not establish any externally reachable publisher. No sockets, firmware changes, V1 changes, or car commands.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    report = verify(a.image)
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print('PASS: scene-loader call edges and two native input adapters; external selection remains unproved.')
