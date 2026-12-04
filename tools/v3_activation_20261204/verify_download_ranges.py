#!/usr/bin/env python3
"""Execute original GP bootloader range checks and bounded request rejection.

Private CPU fixtures only. No programming, erased-state fabrication, device
access, signature bypass, transport acceptance, or application boot is claimed.
The protocol controls are synthetic, not vehicle recordings.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_EXEC
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

REGS = [UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3]
STOP = 0x50000000
SCRATCH = 0x50010000


def sha(b):
    return hashlib.sha256(b).hexdigest()


class Fixture:
    def __init__(self, sections, modeled=False):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        self.u.mem_map(0x40800000, 0x3000000)
        for s in sections:
            d = Path(s['file']).read_bytes()
            assert sha(d) == s['sha256']
            self.u.mem_write(s['address'], d)
        # All retained code/constant/initial-data section pages remain read-only.
        self.u.mem_protect(0x40800000, 0x17a000, UC_PROT_READ | UC_PROT_EXEC)
        self.u.mem_map(STOP, 0x20000)
        self.events = []
        self.modeled = modeled
        self.u.hook_add(UC_HOOK_CODE, self.boundary, begin=0x408282e2, end=0x408282e2)
        self.u.hook_add(UC_HOOK_CODE, self.boundary, begin=0x40828490, end=0x40828490)
        self.u.hook_add(UC_HOOK_CODE, self.boundary, begin=0x40828aa6, end=0x40828aa6)
        for pc in [0x408242b4, 0x40825f4a, 0x4082600a, 0x40834b48,
                   0x40834a18, 0x40834a64, 0x4083fdf8, 0x408318aa]:
            self.u.hook_add(UC_HOOK_CODE, self.trace, begin=pc, end=pc)

    def trace(self, u, pc, size, unused):
        self.events.append({'native': hex(pc), 'args': [hex(u.reg_read(r)) for r in REGS]})

    def boundary(self, u, pc, size, unused):
        assert self.modeled, ('unexpected dependency in range check', hex(pc))
        r = [u.reg_read(x) for x in REGS]
        row = {'modeled_boundary': hex(pc), 'args': [hex(x) for x in r]}
        if pc == 0x408282e2:
            assert r[2] <= 64
            row.update(name='outgoing inter-processor message, not delivered',
                       payload=bytes(u.mem_read(r[3], r[2])).hex())
        elif pc == 0x40828490:
            row['name'] = 'diagnostic logging discarded'
        else:
            row['name'] = 'post-role message forwarding, not delivered'
        self.events.append(row)
        u.reg_write(UC_ARM_REG_R0, 0)
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))

    def call(self, entry, args):
        for r, v in zip(REGS, list(args)+[0]*4):
            self.u.reg_write(r, v)
        self.u.reg_write(UC_ARM_REG_SP, STOP+0xf000)
        self.u.reg_write(UC_ARM_REG_LR, STOP|1)
        self.u.emu_start(entry|1, STOP, count=200000)
        assert self.u.reg_read(UC_ARM_REG_PC) == STOP, ('incomplete call', hex(entry))
        return self.u.reg_read(UC_ARM_REG_R0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--decoded', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    report = {'scope': __doc__, 'source_sha256': sha(Path(__file__).read_bytes()), 'cases': []}
    manifest = json.loads((a.decoded/'report.json').read_text())
    sections = next(x['boot_sections'] for x in manifest['packages'] if x['name'].startswith('flsl_'))
    assert len(sections) == 8
    f = Fixture(sections)
    count = f.call(0x4083fc20, [])
    assert count == 6
    bases = struct.unpack('<6I', f.u.mem_read(0x409520d4, 24))
    sizes = struct.unpack('<6I', f.u.mem_read(0x409520ec, 24))
    counts = struct.unpack('<6H', f.u.mem_read(0x40952104, 12))
    report['ranges'] = [{'base': hex(b), 'sector_size': hex(s), 'sectors': n,
                         'end_exclusive': hex(b+s*n)} for b, s, n in zip(bases, sizes, counts)]
    # Resolve the original registered callbacks without substituting vtables.
    ptr = int.from_bytes(f.u.mem_read(0x40950100, 4), 'little')
    callbacks = struct.unpack('<3I', f.u.mem_read(ptr, 12))
    assert callbacks == (0x40834b49, 0x408363c7, 0x40834e49)
    assert bytes(f.u.mem_read(0x40949658, 8)) == struct.pack('<2I', 2, 0x40825f4b)
    report['callback_table'] = {'address': hex(ptr), 'callbacks': [hex(v) for v in callbacks],
                                'interprocessor_method2': '0x40949658 -> 0x40825f4b'}
    ram = [0x10800000, 0x19800000, 0x40800000, 0x49800000]
    probes = [(b, 0) for b in bases] + [(b+s*n-1, 0) for b, s, n in zip(bases, sizes, counts)]
    probes += [(v, 1) for v in ram] + [(0xd981ffff, 1), (0xde000000, 1)]
    for address, expected in probes:
        f = Fixture(sections)
        result = f.call(0x4083fdf8, [address, SCRATCH, SCRATCH+4, SCRATCH+8])
        assert result == expected, (hex(address), result, expected)
        report['cases'].append({'name': 'original configured-address lookup', 'address': hex(address),
                                'return': result, 'outputs': bytes(f.u.mem_read(SCRATCH, 10)).hex(),
                                'events': f.events})
    for address in ram:
        f = Fixture(sections)
        result = f.call(0x40834a18, [address, 4096, 0, SCRATCH])
        assert result == 0x31
        report['cases'].append({'name': 'original download address predicate', 'address': hex(address),
                                'return': hex(result), 'events': f.events})
    for address in ram:
        f = Fixture(sections, modeled=True)
        # Native role-setting receive code consumes a disclosed synthetic
        # status. It is not an observed boot handshake or authentication grant.
        f.u.mem_write(SCRATCH, bytes([4, 0x71, 0, 0, 0, 1]))
        f.call(0x4082740e, [6, SCRATCH])
        assert bytes(f.u.mem_read(0x4099f178, 1)) == b'\x01'
        # The native parser copies status 4 from this request itself. No host
        # write to program-state, admission checks, or erased-state tables.
        payload = bytes([4, 0, 0]) + struct.pack('>II', address, 4096)
        f.u.mem_write(SCRATCH, payload)
        f.call(0x40825f4a, [len(payload), SCRATCH])
        replies = [x for x in f.events if x.get('modeled_boundary') == '0x408282e2'
                   and x['args'][:2] == ['0xf1', '0x2']]
        assert len(replies) == 1 and replies[0]['payload'].startswith('0131')
        assert any(x.get('native') == '0x40834a18' for x in f.events)
        report['cases'].append({'name': 'synthetic inter-processor request rejected natively',
                                'address': hex(address), 'payload': payload.hex(),
                                'reply': replies[0]['payload'], 'events': f.events})
    report['input_hashes'] = {s['file']: sha(Path(s['file']).read_bytes()) for s in sections}
    assert all(report['input_hashes'][s['file']] == s['sha256'] for s in sections)
    (a.out/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'cases': len(report['cases']), 'configured_ranges': count,
                      'RAM_requests': 'rejected; no external activation or physical acceptance claim'}))


if __name__ == '__main__':
    main()
