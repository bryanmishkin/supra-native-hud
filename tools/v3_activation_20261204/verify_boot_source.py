#!/usr/bin/env python3
"""Run original receiver boot-manager reads offline, stopping before image execution.

This is an internal NOR-source fixture, not external image admission or complete
hardware boot. Timer/cache/UART operations are inert; native parsing, copying,
decompression, source selection and handoff execute from unchanged input code.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_READ
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_R4, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

REGS = [UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3]
STOP = 0x50000000


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run(manager, segments, start, arg=0, damage=False):
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    u.mem_map(0x900000, 0x40000)
    u.mem_write(0x907000, manager)
    u.mem_map(0x08000000, 0x2000000)
    for base, data in segments:
        u.mem_write(base, data)
    if damage:
        u.mem_write(0x08580000, b'X')
    u.mem_protect(0x08000000, 0x2000000, UC_PROT_READ)
    u.mem_map(0x10000000, 0xA500000)
    u.mem_map(0x2ff00000, 0x1000)  # inert secondary-worker status, no ready worker
    u.mem_map(STOP, 0x10000)
    u.reg_write(UC_ARM_REG_SP, STOP+0xf000)
    u.reg_write(UC_ARM_REG_LR, STOP)
    u.reg_write(UC_ARM_REG_R0, arg)
    events = []
    models = {
        0x90ad18: 'UART text output', 0x90ad98: 'UART number output',
        0x90c0c8: 'hardware timer returns deterministic tick',
        0x90c430: 'secondary CPU setup', 0x90c488: 'secondary CPU teardown',
        0x90c5e8: 'secondary CPU synchronization', 0x90c680: 'secondary CPU completion wait',
        0x90bcf0: 'MMU/cache setup', 0x90bdf0: 'MMU/cache teardown',
        0x909e48: 'board shutdown before image entry',
    }

    def boundary(cpu, pc, size, unused):
        values = [cpu.reg_read(r) for r in REGS]
        row = {'pc': hex(pc), 'args': [hex(x) for x in values]}
        if pc in models:
            row['model'] = models[pc]
            if pc == 0x90ad18:
                row['text'] = bytes(cpu.mem_read(values[0], 180)).split(b'\0')[0].decode('ascii')
            result = 1000 if pc == 0x90c0c8 else 0
            cpu.reg_write(UC_ARM_REG_R0, result)
            cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))
        elif pc == 0x90b5ac:
            row['handoff'] = hex(cpu.reg_read(UC_ARM_REG_R4))
            row['scope'] = 'Stop before branch to image; no kernel or application startup claimed'
            cpu.emu_stop()
        else:
            row['native_boundary'] = True
        events.append(row)

    for pc in [*models, 0x90b5ac, 0x90b1a8, 0x90b008, 0x90b110, 0x90b5c0,
               0x909088, 0x90cd20, 0x90cd38, 0x90c4e0]:
        u.hook_add(UC_HOOK_CODE, boundary, begin=pc, end=pc)
    u.emu_start(start, STOP, count=100000000)
    pc = u.reg_read(UC_ARM_REG_PC)
    assert pc in [STOP, 0x90b5ac], ('native execution did not reach expected boundary', hex(pc))
    result = {'start': hex(start), 'argument': hex(arg), 'final_pc': hex(pc),
              'return': hex(u.reg_read(UC_ARM_REG_R0)), 'events': events}
    return u, result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--decoded', type=Path, required=True)
    p.add_argument('--supra008', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    m = json.loads((a.decoded/'report.json').read_text())
    pkg = next(x for x in m['packages'] if x['name'] == 'flsl_00005ffa.bin.007_001_001')
    segment = next(x for x in pkg['segments'] if x['dst'] == 0xdc580000)
    data = Path(segment['file']).read_bytes()
    assert sha(data) == segment['sha256']
    # Native NXP image-vector table supplies the base and exact image extent.
    ivt = struct.unpack_from('<8I', data, 0x601000)
    assert ivt[:6] == (0x412000d1, 0x909000, 0, 0x90802c, 0x908020, 0x908000)
    base, size, plugin = struct.unpack_from('<3I', data, 0x601020)
    assert (base, size, plugin) == (0x907000, 0x1030c, 0)
    manager = data[0x600000:0x600000+size]
    report = {'scope': __doc__, 'source_sha256': sha(Path(__file__).read_bytes()),
              'package_segment_sha256': sha(data), 'manager_sha256': sha(manager),
              'ivt': [hex(x) for x in ivt], 'cases': []}
    for entry, expected in [(0x90cd20, 0x20000), (0x90cd38, 0x580000)]:
        _, r = run(manager, [], entry)
        assert r['return'] == hex(expected)
        report['cases'].append(r)
    # Embedded GP bootloader, using its original updater destination. The
    # updater's copy itself is not run: this fixture supplies the resulting
    # retained NOR layout and never calls a programming routine.
    cpu, r = run(manager, [(0x08020000, data[0x300000:0x600000])], 0x90b4c8, 0x20000)
    assert r['events'][-1]['handoff'] == '0x10800000'
    boot_verified = []
    assert len(pkg['boot_sections']) == 8
    for section in pkg['boot_sections']:
        expected = Path(section['file']).read_bytes()
        assert sha(expected) == section['sha256']
        physical = (section['address'] & 0x0fffffff)+0x10000000
        actual = bytes(cpu.mem_read(physical, len(expected)))
        assert actual == expected
        boot_verified.append({'address': hex(physical), 'bytes': len(actual), 'sha256': sha(actual)})
    r.update(name='embedded original GP bootloader NOR sections', verified_sections=boot_verified)
    report['cases'].append(r)
    (a.out/'progress.json').write_text(json.dumps(report, indent=2))
    # Exact original programming-package body, no custom image supplied.
    cpu, r = run(manager, [(0x08580000, data)], 0x90b4c8, 0x580000)
    assert r['events'][-1]['handoff'] == '0x10800000'
    size = struct.unpack_from('<I', data, 16)[0]
    body = data[20:20+size]
    copied = bytes(cpu.mem_read(0x10800000, size))
    assert copied == body
    r.update(name='original FLSL NANDboot body', copied_bytes=size, copied_sha256=sha(copied))
    report['cases'].append(r)
    (a.out/'progress.json').write_text(json.dumps(report, indent=2))
    # Application package is a separate flash-layout fixture, never combined
    # with the overlapping FLSL image or installed into a running emulator.
    flash = [(int(f.name.split('-')[1], 16)-0xdc000000+0x08000000, f.read_bytes())
             for f in sorted(a.supra008.glob('5ffc-*-flash.bin'))]
    assert flash
    cpu, r = run(manager, flash, 0x90b4c8, 0x580000)
    assert r['events'][-1]['handoff'] == '0x10800000'
    verified = []
    for f in sorted(a.supra008.glob('5ffc-*.bin')):
        if '-flash' in f.name:
            continue
        address = int(f.stem.split('-')[1], 16)
        expected = f.read_bytes()
        physical = (address & 0x0fffffff)+0x10000000
        # Container size includes zero-initialized memory; only encoded bytes
        # are copied by this native boot routine. Compare against retained data.
        actual = bytes(cpu.mem_read(physical, len(expected)))
        assert actual == expected, (f.name, sha(actual), sha(expected))
        verified.append({'address': hex(physical), 'bytes': len(expected), 'sha256': sha(actual)})
    r.update(name='original SWFL008 NORboot sections', verified_sections=verified)
    report['cases'].append(r)
    _, bad = run(manager, flash, 0x90b1a8, 0x580000, damage=True)
    assert bad['return'] == '0xffffffff'
    assert not any(x['pc'] in ['0x90b008', '0x90b110'] for x in bad['events'])
    bad['name'] = 'synthetic bad magic control, decoder only'
    report['cases'].append(bad)
    report['inputs_after'] = {'package_segment_sha256': sha(Path(segment['file']).read_bytes()),
                             'supra_files': {f.name: sha(f.read_bytes()) for f in sorted(a.supra008.glob('5ffc-*.bin'))}}
    assert report['inputs_after']['package_segment_sha256'] == report['package_segment_sha256']
    (a.out/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'cases': len(report['cases']), 'sections_match': len(verified),
                      'scope': 'Original flash-source copying and handoff; no external admission or boot claim'}))


if __name__ == '__main__':
    main()
