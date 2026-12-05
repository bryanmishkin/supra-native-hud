#!/usr/bin/env python3
"""Run original 008 gear receive/cache/publication, then staged SPA rejection.

Offline native-code fixture. No vehicle access or firmware patches. The receiver
entry invokes its own notification; SPA/widget callbacks are separately staged
from verified initialized registrations, not claimed as scheduler execution.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                               UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR,
                               UC_ARM_REG_PC)


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Native:
    SCRATCH = 0x70000000
    END = SCRATCH + 0x1f000
    REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
    OBSERVE = {0x142388: 'cache_update', 0x14abe2: 'notification',
               0x191178: 'publication', 0x1aa354: 'mark_pending',
               0x2c97ce: 'spa', 0x23c7a8: 'widget'}
    BOUNDARIES = {0x3a8580: 'lock', 0x3a8698: 'unlock',
                  0x159dee: 'log', 0x2de392: 'log'}

    def __init__(self, gp, ram):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        self.ram = ram
        for start, data in ((0x10000, gp), (0xc60000, ram)):
            self.u.mem_map(start, (len(data) + 4095) & ~4095)
            self.u.mem_write(start, data)
        self.u.mem_map(self.SCRATCH, 0x20000)
        self.events = []
        self.boundaries = {}
        self.u.hook_add(UC_HOOK_CODE, self.hook)

    def read(self, address, size):
        return bytes(self.u.mem_read(address, size))

    def word(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]

    def ret(self):
        self.u.reg_write(UC_ARM_REG_PC, self.u.reg_read(UC_ARM_REG_LR))

    def hook(self, uc, address, size, unused):
        if address == self.END:
            uc.emu_stop()
            return
        regs = [uc.reg_read(r) for r in self.REGS]
        if address in self.OBSERVE:
            event = dict(entry=hex(address), kind=self.OBSERVE[address], regs=regs)
            if address == 0x142388:
                event['decoded'] = self.read(regs[2], 12).hex()
            elif address == 0x191178:
                n = struct.unpack('<H', self.read(0x51cb5c + 2*regs[1], 2))[0]
                event.update(signal=hex(regs[1]), size=n,
                             bytes=self.read(regs[0], n).hex())
            self.events.append(event)
        if address in self.BOUNDARIES or address in (0x3a2c54, 0x3a5280):
            key = hex(address)
            self.boundaries[key] = self.boundaries.get(key, 0) + 1
            if address == 0x3a2c54:
                assert regs[2] <= 4096, 'unexpected copy extent'
                uc.mem_write(regs[0], self.read(regs[1], regs[2]))
            elif address == 0x3a5280:
                assert regs[1] <= 4096, 'unexpected clear extent'
                uc.mem_write(regs[0], bytes(regs[1]))
            self.ret()

    def call(self, entry, *args):
        for reg, value in zip(self.REGS, args):
            self.u.reg_write(reg, value)
        self.u.reg_write(UC_ARM_REG_SP, self.SCRATCH + 0xf000)
        self.u.reg_write(UC_ARM_REG_LR, self.END | 1)
        self.u.emu_start(entry | 1, 0, count=200000)
        assert self.u.reg_read(UC_ARM_REG_PC) == self.END, 'native call did not return'
        return self.u.reg_read(UC_ARM_REG_R0)

    def reset(self):
        self.u.mem_write(0xc60000, self.ram)
        self.u.mem_write(self.SCRATCH, bytes(0x20000))
        self.events.clear()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('graphics_processor', type=Path)
    p.add_argument('initialized_ram', type=Path)
    p.add_argument('source_report', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists(), 'refusing to overwrite evidence'
    gp, ram, raw_source = (a.graphics_processor.read_bytes(),
                           a.initialized_ram.read_bytes(), a.source_report.read_bytes())
    assert digest(gp) == '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
    assert digest(ram) == 'c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a'
    assert digest(raw_source) == '94fbfeb83de8c6d5b409b5a98c22d7d5f88e546fde52518108cb6389ebb25575'
    source = json.loads(raw_source)
    n = Native(gp, ram)
    owner = n.word(n.word(0x23c7c0))
    assert owner == 0x12121a0 and n.word(owner) == 0x59c8dc
    assert n.word(n.word(owner) + 0x74) == 0x23b48f
    assert n.read(owner + 0x18, 1) == b'\x01', 'do not substitute owner selection'
    assert struct.unpack('<6I', n.read(0x492ee8, 24)) == (
        0x18e018e, 12, 0, 0x1536f7, 0x141113, 0)
    assert n.word(0x48d040) == 0xd5c894 and n.word(0x48f900) == 0x14abe3
    assert struct.unpack('<2I', n.read(0xb1da24 + 8*165, 8)) == (0xac, 0xf4)
    registrations = {0x238ece4: (0x2c97cf, 0xac),
                     0x238e3fc: (0x23c7a9, 0xac),
                     0x238e404: (0x23c7a9, 0x17f)}
    for address, pair in registrations.items():
        assert struct.unpack('<2I', n.read(address, 8)) == pair
    checks = []
    for row in source['records']:
        n.reset()
        before = n.read(owner + 0x1a, 2)
        wire = bytes.fromhex(row['receiver_wire'])
        decoded = struct.pack('<4H4B', *row['gear_record'])
        n.u.mem_write(n.SCRATCH, wire)
        n.call(0x141112, 0, n.SCRATCH)
        receive_events = list(n.events)
        assert [e['kind'] for e in receive_events] == [
            'cache_update', 'notification', 'publication', 'mark_pending']
        assert receive_events[0]['decoded'] == decoded.hex()
        published = receive_events[2]
        assert published['signal'] == '0xac' and published['size'] == 10
        assert published['bytes'] == decoded[:10].hex()
        cache = n.word(0x51b55c + 4*0xac)
        assert n.read(cache, 10) == decoded[:10]
        # Read actual pending flags; native 1AA354 is executed, not modeled.
        flags_address = n.word(0x1aa3e8) + 0xac
        assert n.read(flags_address, 1)[0] & 1
        n.events.clear()
        computed_crc = n.call(0x2ddccc, 0x23, cache, 9) & 0xff
        # Separate scheduler boundary. Invoke only the retained registered
        # callback, with the native-published cache; do not fix its bytes/flags.
        n.call(n.word(0x238ece4) & ~1, 0xac, cache)
        spa_events = list(n.events)
        signals = [e['signal'] for e in spa_events if e['kind'] == 'publication']
        assert signals == ['0xcc'], 'unexpected SPA result requires inspection'
        spa_state = n.word(0x2c9a14)
        errors = n.read(spa_state + 2, 1)[0]
        assert errors & 1, 'snapshot counter control unexpectedly accepted'
        assert bool(errors & 2) == (computed_crc != decoded[9])
        n.call(n.word(0x238e3fc) & ~1, 0xac, cache)
        assert n.read(owner + 0x1a, 2) == before
        checks.append(dict(can_id=row['can_id'], mode_fixture=row['mode_fixture'],
                           raw=row['raw'], enum=row['gear_record'][0],
                           wire=wire.hex(), decoded=decoded.hex(),
                           published=published['bytes'], receive_events=receive_events,
                           native_pending=True, source_counter=decoded[10],
                           source_crc=decoded[11], spa_counter=decoded[8],
                           spa_received_crc=decoded[9], spa_computed_crc=computed_crc,
                           spa_error_bits=errors, spa_publications=signals,
                           retained_widget_unchanged=True))
    report = dict(gp_sha256=digest(gp), ram_sha256=digest(ram),
                  source_report_sha256=digest(raw_source), cases=len(checks),
                  registrations={hex(k): [hex(x) for x in v]
                                 for k, v in registrations.items()},
                  checks=checks, modeled_boundary_counts=n.boundaries,
                  automatic='141112 -> 142388 -> 14ABE2 -> 191178/1910F0 -> 1AA354',
                  staged='Registered SPA and widget callbacks invoked separately; no global scheduler.',
                  boundaries='Single-thread lock/unlock and log sinks inert; memcpy/zeroing modeled. No gear parser, notification, publisher, CRC, pending mark, SPA predicate or owner flag replaced.',
                  result='Original 12-byte receive cache automatically publishes its first 10 bytes as AC and marks pending. Retained SPA rejects staged delivery, publishes CC diagnostics only; original widget ignores AC.',
                  limits='Synthetic source records and laboratory initialized snapshot. No physical configuration identity, complete display update, head-unit access or installed-car mapping.')
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps({k: report[k] for k in ('cases', 'automatic', 'result', 'limits')}))


if __name__ == '__main__':
    main()
