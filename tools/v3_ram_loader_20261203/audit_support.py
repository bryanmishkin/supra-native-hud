#!/usr/bin/env python3
"""Exact008 RAM-loader leads: section metadata and native ELF output direction.

Executes only a newly identified core-header writer in a bounded CPU fixture.
The three output callbacks and endian global are explicit fixture boundaries.
This does not execute an ELF loader, a remote service or a receiver application.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v3_destination_20261203'))
from audit_edges import edges, literals

OS_SHA = '39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
META_SHA = 'd6772501c367fcb7fc25c6ede5d05d961def32c81cdd937f4d65b6fc50a7922a'


def verify(decoded):
    segments = []
    for path in sorted(decoded.glob('5ffc-*.bin')):
        if 'flash' in path.name:
            continue
        data = path.read_bytes()
        segments.append((int(path.stem.split('-')[1],16), data, path.name))
    assert len(segments) == 16
    by_name = {name: data for _, data, name in segments}
    os_image = by_name['5ffc-40800000.bin']
    metadata = by_name['5ffc-408da720.bin']
    assert hashlib.sha256(os_image).hexdigest() == OS_SHA
    assert hashlib.sha256(metadata).hexdigest() == META_SHA

    section_rows = []
    # These linked records have next/name/start/size/flags/reserved words.
    address, seen = 0x408DA780, set()
    while 0x408DA720 <= address < 0x408DB0FC:
        assert address not in seen
        seen.add(address)
        offset = address-0x408DA720
        nxt, name, start, size, flags, reserved = struct.unpack_from('<6I', metadata, offset)
        name_offset = name-0x408DA720
        assert offset+24 == name_offset and 0 <= name_offset < len(metadata)
        text = metadata[name_offset:].split(b'\0',1)[0].decode('ascii')
        section_rows.append(dict(record=hex(address), name=text, start=hex(start), size=size,
                                 flags=hex(flags), next=hex(nxt)))
        address = nxt
    chosen = {x['name']: x for x in section_rows if x['name'] in ('.text','.loadertext','.download','.mr_rwe__download','.mr__core')}
    assert set(chosen) == {'.text','.loadertext','.download','.mr_rwe__download','.mr__core'}
    assert chosen['.text']['size'] == len(os_image)
    assert all(chosen[k]['size'] == 0 for k in ('.loadertext','.download','.mr_rwe__download'))
    assert chosen['.mr__core']['size'] == 0x200000

    # Exact-name occurrences are cross-component coverage, not absence proof.
    name_hits = []
    for base,data,name in segments:
        start = 0
        while (start := data.find(b'loader_pages\0',start)) >= 0:
            name_hits.append(dict(image=name, load_address=hex(base+start), offset=hex(start)))
            start += 1
    assert name_hits == [dict(image='5ffc-40800000.bin',load_address='0x408a7240',offset='0xa7240')]

    tests = []
    for endian in (1,2):
        u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        u.mem_map(0x40800000,0x100000)
        for base,data,_ in segments:
            if 0x40800000 <= base < 0x40900000:
                u.mem_write(base,data)
        u.mem_map(0x40F50000,0x10000)
        u.mem_map(0x50000000,0x20000)
        u.mem_write(0x40F5A724,struct.pack('<I',endian))
        u.mem_write(0x50002000,struct.pack('<4I',0,0x50000100,0x50000200,0x50000300))
        output = bytearray()
        calls, writes = [], []

        def hook(cpu,pc,size,data):
            if pc not in (0x50000100,0x50000200,0x50000300):
                return
            args = [cpu.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
            if pc == 0x50000100:
                output.extend(cpu.mem_read(args[0],args[1]))
                result = args[1]
            else:
                result = 0
            calls.append(dict(callback=hex(pc),args=[hex(x) for x in args],returned=result))
            cpu.reg_write(UC_ARM_REG_R0,result)
            cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))

        def written(cpu,access,address,size,value,data):
            assert 0x50000000 <= address < address+size <= 0x50020000, hex(address)
            writes.append((address,size))

        u.hook_add(UC_HOOK_CODE,hook)
        u.hook_add(UC_HOOK_MEM_WRITE,written)
        for reg,value in [(UC_ARM_REG_R0,0x50002000),(UC_ARM_REG_R1,1),
                          (UC_ARM_REG_R2,0x11223344),(UC_ARM_REG_R3,0x55667788),
                          (UC_ARM_REG_SP,0x5001F000),(UC_ARM_REG_LR,0x50000000)]:
            u.reg_write(reg,value)
        u.emu_start(0x40836F94,0x50000000,count=100000)
        assert u.reg_read(UC_ARM_REG_PC) == 0x50000000
        assert len(output) == 52 and output[:4] == b'\x7fELF'
        order = '>' if endian == 1 else '<'
        etype,machine = struct.unpack_from(order+'HH',output,16)
        assert etype == 4 and machine == 40
        assert struct.unpack_from(order+'I',output,24)[0] == 0
        tests.append(dict(endian_global=endian, elf_header=output.hex(), bytes=len(output),
                          elf_type=etype, machine=machine, entrypoint=0, calls=calls,
                          writes_only_fixture_stack=True, write_count=len(writes)))

    targets = {0x40837378,0x40836F94,0x408AF1BC,0x408A71F8}
    raw_edges = edges(os_image,targets,0x40800000)
    header_edges = [x for x in raw_edges if int(x['target'],16) in (0x40837378,0x40836F94)]
    actual_header_edges = [x for x in header_edges if x['mode'] == 'ARM']
    assert {(x['site'],x['target']) for x in actual_header_edges} == {
        ('0x40837004','0x40837378'), ('0x40837298','0x40836f94')}
    discarded = [dict(x, reason='Thumb decoding inside the established ARM instruction stream')
                 for x in header_edges if x['mode'] == 'Thumb']
    assert {x['site'] for x in discarded} == {'0x40836a76','0x40836fda'}
    return dict(passed=True, scope=__doc__,
        inputs=[dict(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()) for _,data,name in segments],
        sections=section_rows, selected_sections=chosen, next_section_record=hex(address),
        loader_name_occurrences=name_hits, raw_branch_candidates=raw_edges,
        classified_header_callers=actual_header_edges, discarded_header_candidates=discarded,
        stored_addresses=literals(os_image,targets,0x40800000), core_header_tests=tests,
        conclusion='ELF constant is consumed by an ET_CORE header writer, not demonstrated executable admission. Loader/download section extents are zero; this does not alone exclude code elsewhere or other configurations.',
        limits=['The native memcpy and header construction execute unchanged; output callbacks are modeled, not a real filesystem or service.',
                'No source executable is supplied, parsed, mapped or started.',
                'One exact-name occurrence is a client reference; no server absence is inferred from strings alone.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoded',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    report=verify(args.decoded)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('passed','selected_sections','conclusion')},indent=2))


if __name__ == '__main__':
    main()
