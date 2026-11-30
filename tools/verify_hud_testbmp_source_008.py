#!/usr/bin/env python3
"""Bounded offline execution of the working TestBmp selector and source list.

No networking, image registration, firmware patching or display operations.
Does not claim exhaustive external-interface absence or car readiness.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_SP
from verify_hud_asset_package_008 import Native, SHA

DATA_SHA = 'bb8aa02a0523f1e1e68c0dbba9ce8e2e4ec9d73903e38c8d9ce27027088da996'


def verify(decoded):
    code = (decoded / '5ffc-49800000.bin').read_bytes()
    data = (decoded / '5ffc-4a450000.bin').read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA or hashlib.sha256(data).hexdigest() != DATA_SHA:
        raise ValueError('Requires exact 008 code and initialized data')
    n = Native(code)
    n.u.mem_write(0xc60000, data)
    # Execute only the native table-initialization slice, not the constructor.
    n.u.reg_write(UC_ARM_REG_SP, 0x31fe000)
    n.u.emu_start(0x298357, 0x2983cc, count=1000)
    def string(ptr):
        return bytes(n.u.mem_read(ptr, 160)).split(b'\0', 1)[0].decode('ascii')
    table = []
    for i in range(25):
        address = 0xc85990 + 8 * i
        selector = n.u.mem_read(address, 1)[0]
        ptr = n.word(address + 4)
        table.append({'selector': selector, 'name': string(ptr), 'pointer': hex(ptr)})
    assert len({r['selector'] for r in table}) == 25
    expected = {r['selector']: r for r in table}
    names = []
    for selector in range(256):
        ptr, _ = n.call(0x298331, selector)
        assert ptr == (int(expected[selector]['pointer'], 16) if selector in expected else 0)
        names.append(string(ptr) if ptr else None)
    assert 'grid_and_circles' in names[0x5c]
    assert 'measure_1_5x13' in names[0x5d]

    source, widget = 0x3001000, 0x3002000
    reads, writes = set(), set()
    def read_hook(uc, access, address, size, value, user):
        reads.update(range(address, address + size))
    def write_hook(uc, access, address, size, value, user):
        writes.update(range(address, address + size))
    rh = n.u.hook_add(UC_HOOK_MEM_READ, read_hook)
    wh = n.u.hook_add(UC_HOOK_MEM_WRITE, write_hook)
    controls = 0
    # Extra bytes are fixture memory, NOT a claim the external parser accepts
    # extended packets. Verify what the native widget callback actually reads.
    for selector in range(256):
        for enabled in (0, 1, 2, 255):
            control = bytes((selector, 17, 31, 53, enabled))
            n.u.mem_write(source, control + b'custom-performance-image\0' + bytes(128))
            n.u.mem_write(widget, bytes([0xa5]) * 64)
            reads.clear(); writes.clear()
            n.call(0x298023, widget, source)
            assert reads == set(range(source, source + 5))
            assert writes == set(range(widget + 0x18, widget + 0x1e))
            assert bytes(n.u.mem_read(widget + 0x18, 6)) == control + b'\1'
            assert bytes(n.u.mem_read(widget + 0x10, 4)) == b'\xa5' * 4
            controls += 1
    n.u.hook_del(rh); n.u.hook_del(wh)

    # Startup descriptor builder uses loader state. Exercise two different
    # synthetic source addresses, retaining exact native constants and code.
    sources = []
    loader, count = 0x3007000, 0x3007100
    for memory, stream in ((0x4000000, 0x3008000), (0x4100000, 0x3008100)):
        n.words(loader, memory); n.words(loader + 0x98, stream)
        result, _ = n.call(0x17d2c7, loader, count)
        assert n.u.mem_read(count, 1)[0] == 2
        rows = []
        for i in range(2):
            ptr, name, kind = struct.unpack('<3I', n.u.mem_read(result + i * 12, 12))
            rows.append({'source': hex(ptr), 'name': string(name), 'type': kind})
        assert [r['type'] for r in rows] == [1, 4]
        assert [r['name'] for r in rows] == ['Asset_Target_part_init.bin', 'Asset_Target_part_main.bin']
        assert [r['source'] for r in rows] == [hex(memory), hex(stream)]
        sources.append(rows)
    return {
        'passed': True, 'code_sha256': SHA, 'initialized_data_sha256': DATA_SHA,
        'resolver_cases': 256, 'control_cases': controls, 'factory_bindings': table,
        'control_input_bytes_read': 5, 'provider_pointer_unchanged': True,
        'startup_descriptor_cases': sources, 'intercepts': dict(n.intercepts),
        'car_ready': False,
        'conclusion': 'The working TestBmp callback takes selector/RGB/enable, not an uploaded resource ID or filename. Startup yields memory and existing-stream descriptors, not file-path descriptors. Filename-looking package labels do not demonstrate a writable external file.',
        'limits': 'Native bounded slices and resolver execute with initialized data. Loader source addresses and widget are synthetic; allocation is intercepted. No external admission, boot flash reads, complete startup, display update, rendering, car cleanup or universal absence of an alternate external loader is proved.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoded', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.decoded)
    with args.output.open('x') as out:
        json.dump(result, out, indent=2); out.write('\n')
    print('PASS: 256 native selectors, 1024 control records, two startup source fixtures. Offline only; car_ready=false.')


if __name__ == '__main__':
    main()
