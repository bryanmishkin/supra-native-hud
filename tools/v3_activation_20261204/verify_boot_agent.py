#!/usr/bin/env python3
"""Bounded native GP debug-device construction; not external code admission.

Execute the original early-init walker and its first configured constructor.
Stop before the next initializer. All constructor callees execute natively;
no return values, owners, permissions, or function tables are substituted.
This establishes device construction, not a working transport or RAM loader.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_EXEC
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

KERNEL_SHA = 'fb64a8cad28ecb8ebe3091e491d51344ee1ae137d31a1a0616319505e24e2340'
STOP = 0x50000000
SCRATCH = STOP + 0x10000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def word(u, address):
    return struct.unpack('<I', u.mem_read(address, 4))[0]


def string(u, address):
    return bytes(u.mem_read(address, 256)).split(b'\0', 1)[0].decode('ascii')


class Fixture:
    def __init__(self, sections):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        self.u.mem_map(0x40800000, 0x3b00000)
        self.u.mem_map(STOP, 0x20000)
        for section in sections:
            data = Path(section['file']).read_bytes()
            assert sha(data) == section['sha256']
            self.u.mem_write(section['address'], data)
        self.u.mem_protect(0x40800000, 0x144000, UC_PROT_READ | UC_PROT_EXEC)
        self.initial = self.u.context_save()
        self.events = []
        self.boundary = None
        self.instructions = 0
        self.u.hook_add(UC_HOOK_CODE, self.observe)

    def observe(self, u, pc, size, unused):
        self.instructions += 1
        if pc == self.boundary:
            u.emu_stop()
        if pc == 0x4092471c:
            self.events.append({'entry': hex(pc), 'owner': hex(u.reg_read(UC_ARM_REG_R0)),
                                'name': string(u, u.reg_read(UC_ARM_REG_R1))})

    def call(self, entry, arg=0, boundary=None, arg1=0, arg2=0):
        self.u.context_restore(self.initial)
        self.u.reg_write(UC_ARM_REG_R0, arg)
        self.u.reg_write(UC_ARM_REG_R1, arg1)
        self.u.reg_write(UC_ARM_REG_R2, arg2)
        self.u.reg_write(UC_ARM_REG_SP, STOP + 0xf000)
        self.u.reg_write(UC_ARM_REG_LR, STOP | 1)
        self.boundary = boundary
        self.instructions = 0
        self.u.emu_start(entry | 1, STOP, count=300000)
        assert self.u.reg_read(UC_ARM_REG_PC) == (boundary or STOP)
        return self.u.reg_read(UC_ARM_REG_R0)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--decoded', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((args.decoded / 'report.json').read_text())
    sections = next(p['boot_sections'] for p in manifest['packages'] if p['name'].startswith('flsl_'))
    assert len(sections) == 8 and sections[0]['sha256'] == KERNEL_SHA
    f = Fixture(sections)
    report = {'scope': __doc__, 'source_sha256': sha(Path(__file__).read_bytes()),
              'inputs': sections, 'modeled_calls': [], 'cases': []}
    try:
        assert word(f.u, 0x4096a160) == 0x4096a280
        assert word(f.u, 0x4096a280) == 0x4080de21
        assert word(f.u, 0x4096a164) == 0x4096a290
        assert word(f.u, 0x4096a290) == 0x4080f2af
        report['original_dispatch'] = ['40915d00', '4096a160', '4096a280', '4080de21']
        f.call(0x40915d00, 0x4096a160, boundary=0x4080f2ae)
        assert [e['name'] for e in f.events] == ['DebugDev[0]', 'DebugDev[1]', 'DebugDev[2]']
        assert bytes(f.u.mem_read(0x431e6c0c, 1)) == b'\x03'
        report['cases'].append({'name': 'original early-init walker constructs three devices',
                                'instructions': f.instructions, 'events': list(f.events),
                                'stopped_before_next_initializer': '0x4080f2ae'})
        first = bytes(f.u.mem_read(0x431e6c0c, 4 + 3 * 0xd78))
        (args.out / 'native-debug-devices.bin').write_bytes(first)
        f.events.clear()
        f.call(0x40915d00, 0x4096a160, boundary=0x4080f2ae)
        assert not f.events and bytes(f.u.mem_read(0x431e6c0c, len(first))) == first
        report['cases'].append({'name': 'constructor repeated at existing count; no duplicate devices',
                                'instructions': f.instructions, 'state_sha256': sha(first)})
        assert f.call(0x40817794) == 0
        report['cases'].append({'name': 'Debug (INDRT) module initializer', 'return': 0,
                                'instructions': f.instructions, 'limit': 'Two-instruction stub, not transport initialization'})
        assert f.call(0x4080b8f0) == 2220
        report['cases'].append({'name': 'configured agent port getter', 'value': 2220,
                                'limit': 'Configured scalar, not a listening physical endpoint'})
        getters = []
        for descriptor in (0x4096a32c, 0x40974fd8):
            entry = word(f.u, descriptor)
            assert f.call(entry, SCRATCH) == 0
            raw = bytes(f.u.mem_read(SCRATCH, 0x40))
            getters.append({'descriptor': hex(descriptor), 'getter': hex(entry),
                            'name': string(f.u, word(f.u, SCRATCH)),
                            'callbacks': [hex(v) for v in struct.unpack('<16I', raw)]})
        assert [g['name'] for g in getters] == ['VirtualDebug', 'StandardIODevice']
        report['cases'].append({'name': 'configured transport descriptor getters', 'descriptors': getters,
                                'limit': 'Original callback construction, not driver readiness or external reachability'})
        layouts = []
        for layout in (0, 1, 2, 3, 4, 20):
            # Disclosed model of the native hardware-ID cache. This does not
            # change input code, substitute a callee, or admit an executable.
            f.u.mem_write(0x4319f088, struct.pack('<I', layout))
            result = f.call(0x4082effa)
            expected = 32 if layout in (3, 4, 20) else 64
            assert result == expected
            layouts.append({'modeled_hardware_id': layout, 'flash_mib': result})
        report['cases'].append({'name': 'original hardware-ID to flash-size selection',
                                'cases': layouts,
                                'limit': 'Models hardware-ID cache only; physical board ID is unverified'})
        assert all(word(f.u, a) == 0 for a in (0x4081ed48, 0x4081ed84, 0x4081ed88))
        f.events.clear()
        f.call(0x4081ec74, boundary=0x4081ecdc)
        assert [e['name'] for e in f.events] == ['GipcTargetIODev']
        assert word(f.u, 0x4096a338) == 1
        assert word(f.u, 0x433004f8 + 0x14) == 0x4081eb29
        assert f.call(0x4081eb28, 0x433004f8, arg1=0, arg2=SCRATCH) == 0
        assert word(f.u, SCRATCH) == 1
        report['cases'].append({'name': 'native GIPC constructor and its actual property callback',
                                'events': list(f.events), 'configuration_literals': ['0x4081ed48', '0x4081ed84', '0x4081ed88'],
                                'all_configuration_literals_zero': True, 'native_state': 1,
                                'property_call_status': 0, 'property_zero_value': 1,
                                'boundary': '0x4081ecdc before original failure handling',
                                'limit': 'This configured GIPC channel has no buffer setup; not closure of other agent transports'})
        report['passed'] = True
    finally:
        report['inputs_unchanged'] = all(sha(Path(s['file']).read_bytes()) == s['sha256'] for s in sections)
        (args.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'passed': report['passed'], 'cases': len(report['cases']),
                      'inputs_unchanged': report['inputs_unchanged']}))


if __name__ == '__main__':
    main()
