#!/usr/bin/env python3
"""Execute the stock Supra008 side-queue recipient in an isolated native fixture.

No sockets, target writes, patched code, invented service class or display claim.
The saved physical dump does not resolve these heap pointers. Original worker
constructors therefore run with disclosed allocator/mutex/queue OS boundaries.
"""
import argparse
import hashlib
import json
import struct
import traceback
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import (
    UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
    UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7, UC_ARM_REG_SP,
    UC_ARM_REG_LR, UC_ARM_REG_PC,
)

CODE_PATH = 'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
RAM_PATH = 'outputs/hud-initialized-state-2026-12-01/normal-ram.bin'
CODE_SHA = '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
RAM_SHA = 'c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a'
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
END, STACK, INPUT, RECORD = 0x90FFFF0, 0x90F0000, 0x9001000, 0x9002000
SERVICES = [('B005', 0xEC9FE0, 0x59A64, 0xC10304),
            ('B011', 0xEB33D0, 0x16C0C, 0xC105F4),
            ('B00A', 0xE94C70, 0xA5D4, 0xC0FF94)]


class Native:
    def __init__(self, code, ram):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        for base, data in [(0x10000, code), (0xC60000, ram)]:
            self.u.mem_map(base, (len(data) + 4095) & ~4095)
            self.u.mem_write(base, data)
        self.u.mem_map(0x9000000, 0x100000)
        self.alloc = 0x9010000
        self.mutex = 0x9080000
        self.events = []
        self.pending = []
        self.stops = set()
        self.hit = None
        self.recent = []
        self.u.hook_add(UC_HOOK_CODE, self.hook)

    def read(self, address, size):
        return bytes(self.u.mem_read(address, size))

    def word(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]

    def args(self):
        return [self.u.reg_read(r) for r in REGS]

    def return_value(self, value):
        self.u.reg_write(UC_ARM_REG_R0, value & 0xFFFFFFFF)
        self.u.reg_write(UC_ARM_REG_PC, self.u.reg_read(UC_ARM_REG_LR))

    def hook(self, uc, pc, size, unused):
        self.recent.append(hex(pc))
        self.recent = self.recent[-32:]
        if pc in self.stops:
            self.hit = dict(pc=hex(pc), args=[hex(x) for x in self.args()])
            uc.emu_stop()
            return
        a = self.args()
        if pc == 0x392CF8:  # new: modeled storage; original constructors execute
            assert 0 < a[0] <= 0xA24
            address = self.alloc
            self.alloc += (a[0] + 15) & ~15
            self.events.append(dict(boundary='allocate', bytes=a[0], result=hex(address)))
            self.return_value(address)
        elif pc == 0x139982:  # OS mutex creation only
            self.mutex += 16
            self.events.append(dict(boundary='mutex_create', result=hex(self.mutex)))
            self.return_value(self.mutex)
        elif pc in (0x139B38, 0x139B24):
            assert 0x9080000 < a[0] <= self.mutex
            self.events.append(dict(boundary='mutex_lock' if pc == 0x139B38 else 'mutex_unlock', handle=hex(a[0])))
            self.return_value(0)
        elif pc == 0x139C90:
            assert a[0] == self.word(0xE75D04) and a[2:] == [0x74, 0x32]
            raw = self.read(a[1], a[2])
            self.pending.append(raw)
            self.events.append(dict(boundary='queue_send', handle=hex(a[0]), raw=raw.hex(), bytes=a[2]))
            self.return_value(0)
        elif pc == 0x139EC4:
            assert a[0] == self.word(0xE75D04) and a[2:] == [0x74, 0]
            if self.pending:
                raw = self.pending.pop(0)
                uc.mem_write(a[1], raw)
                self.events.append(dict(boundary='queue_receive', raw=raw.hex(), bytes=len(raw)))
                self.return_value(0)
            else:
                self.events.append(dict(boundary='queue_receive_empty'))
                self.return_value(-1)
        elif pc in (0x159DEE, 0x139836):
            raise AssertionError('Unexpected native diagnostic path at ' + hex(pc))

    def call(self, pc, *args, stops=()):
        self.hit = None
        self.stops = set(stops)
        self.recent = []
        for register, value in zip(REGS, args):
            self.u.reg_write(register, value)
        self.u.reg_write(UC_ARM_REG_SP, STACK)
        self.u.reg_write(UC_ARM_REG_LR, END | 1)
        self.u.emu_start(pc | 1, END, count=400000)
        actual = self.u.reg_read(UC_ARM_REG_PC)
        assert actual == END or actual in self.stops, hex(actual)
        return self.u.reg_read(UC_ARM_REG_R0)


def run(root, report):
    code, ram = [(root / p).read_bytes() for p in (CODE_PATH, RAM_PATH)]
    assert hashlib.sha256(code).hexdigest() == CODE_SHA
    assert hashlib.sha256(ram).hexdigest() == RAM_SHA
    n = Native(code, ram)
    report.update(code_sha256=CODE_SHA, physical_snapshot_sha256=RAM_SHA,
                  mode=n.read(0xE75E10, 1)[0], original_queue=hex(n.word(0xE75D04)),
                  models=n.events, checks=[], owners=[])
    assert report['mode'] == 2
    original = []
    for name, service, offset, vt in SERVICES:
        assert n.word(service + 4) & 0xFFFF == int(name, 16)
        ptr = n.word(service + offset)
        original.append(dict(service=name, object=hex(service), owner_slot=hex(service+offset),
                             saved_pointer=hex(ptr), bytes_at_linear_dump_address=n.read(ptr, 16).hex()))
    report['physical_dump_owner_limitation'] = original
    report['owner_scope'] = ('Saved service headers and registration offsets; heap pointers cannot be followed as a linear virtual dump. '
                             'Worker constructor slice executes with modeled new/mutex creation; these are new fixture instances, not restored heap objects.')
    try:
        # This original worker slice obtains and constructs all three adapters,
        # then stops immediately before its real queue loop. No substituted class.
        n.call(0x15CDCE, stops=(0x15CDE6,))
        assert n.hit['pc'] == '0x15cde6'
        legacy = n.u.reg_read(UC_ARM_REG_R7)
        supra = n.u.reg_read(UC_ARM_REG_R5)
        vehicle = n.u.reg_read(UC_ARM_REG_R6)
        for (name, service, offset, vt), owner in zip(SERVICES, (legacy, supra, vehicle)):
            assert n.word(service + offset) == owner and n.word(owner) == service
            at = 4 if name == 'B00A' else 0xA20
            assert n.word(owner + at) == vt
            type_name = n.read(n.word(n.word(vt+4)+4), 128).split(b'\0', 1)[0].decode('ascii')
            report['owners'].append(dict(service=name, service_object=hex(service), owner=hex(owner),
                                        vtable=hex(vt), class_name=type_name, registration_slot=hex(service + offset)))
        report['checks'].append('original worker constructor slice and native service registration')

        table = []
        for i in range(16):
            enum, kind, pair, single = struct.unpack('<4I', n.read(0xC10774 + i*16, 16))
            table.append(dict(index=i, enum=hex(enum), kind=kind, callback=hex(pair or single)))
        report['dispatch_table'] = table
        first = {}
        for row in table:
            first.setdefault(int(row['enum'], 16), row)
        callbacks = {int(r['callback'], 16) & ~1 for r in table}
        results = []
        for enum, row in first.items():
            n.u.mem_write(RECORD, struct.pack('<I', enum) + bytes(0x70))
            n.call(0x419008, RECORD, legacy, vehicle, supra, stops=callbacks)
            expected = int(row['callback'], 16) & ~1
            assert int(n.hit['pc'], 16) == expected
            args = [int(x, 16) for x in n.hit['args']]
            assert args[:2] == ([vehicle, RECORD] if row['kind'] == 1 else [legacy, supra])
            if row['kind'] != 1:
                assert args[2] == RECORD
            results.append(dict(enum=hex(enum), first_index=row['index'], **n.hit))
        report['native_dispatch'] = results
        assert len(results) == 11
        n.u.mem_write(RECORD, struct.pack('<I', 0xFFFF) + bytes(0x70))
        assert n.call(0x419008, RECORD, legacy, vehicle, supra, stops=callbacks) == 0 and n.hit is None
        report['checks'].append('all 11 unique queue enums select their original callbacks; unknown enum returns unhandled')

        # Zero-ID branch makes no queue record, without pretending to be an upload.
        n.u.mem_write(INPUT, bytes(50))
        n.call(0x15C364, INPUT)
        assert not n.pending
        report['checks'].append('zero message ID produces no queue record')
        updates = []
        for message in ('QUEUE CONTROL A', 'QUEUE CONTROL B'):
            payload = struct.pack('<HB', 0x123, 1) + message.encode() + b'\0'
            payload = payload.ljust(50, b'\0')
            n.u.mem_write(INPUT, payload)
            n.call(0x15C364, INPUT)
            assert len(n.pending) == 1
            raw = n.pending[0]
            assert raw[:54] == struct.pack('<I', 0xEA) + payload
            assert n.call(0x15BDF2, RECORD) == 0 and n.read(RECORD, 0x74) == raw
            # Execute actual dispatcher, mode selection, text handler, native
            # search/copy, stopping at the next notification builder (not renderer).
            n.call(0x419008, RECORD, legacy, vehicle, supra, stops=(0x4178A0,))
            assert n.hit['pc'] == '0x4178a0' and int(n.hit['args'][0], 16) == supra
            assert n.read(supra+6, 3) == struct.pack('<HB', 0x123, 1)
            entries = []
            for i in range(45):
                at = supra + 0x154 + 0x56 + 48*i
                if n.read(at, 2) == struct.pack('<H', 0x123):
                    text = n.read(at+2, 46).split(b'\0', 1)[0].decode('ascii')
                    entries.append(dict(slot=i, text=text))
            assert len(entries) == 1 and entries[0]['text'] == message
            updates.append(dict(input=payload.hex(), queue_record=raw.hex(), cache=entries,
                                stopped_at=n.hit, native_path=['15c364', '15bdaa', '15bdf2', '419008', '419116', '41787a', '419d02', '4178a0']))
        assert updates[0]['cache'][0]['slot'] == updates[1]['cache'][0]['slot']
        report['text_updates'] = updates
        report['checks'].append('two native queue/text updates replace the same B011 text-cache slot')
        # Observe the original overlength rejection branch before its logging;
        # do not skip it, return success, or continue a rejected native operation.
        payload = struct.pack('<HB', 0x123, 1) + b'X'*46 + b'\0'
        n.u.mem_write(INPUT, payload)
        n.call(0x15C364, INPUT)
        assert n.call(0x15BDF2, RECORD) == 0
        n.call(0x419008, RECORD, legacy, vehicle, supra, stops=(0x419D64, 0x4178A0))
        assert n.hit['pc'] == '0x419d64'
        slot = updates[-1]['cache'][0]['slot']
        cached = n.read(supra + 0x154 + 0x56 + 48*slot + 2, 46).split(b'\0', 1)[0]
        assert cached == b'QUEUE CONTROL B'
        report['overlength_control'] = dict(bytes_before_nul=46, stopped_at=n.hit,
                                             prior_text_preserved=cached.decode(),
                                             scope='Native rejection branch observed; logger/unlock/error return not executed.')
        report['checks'].append('46-byte text reaches native rejection branch without overwriting prior text')
        # Empty queue reports unavailable; it is not manufactured into a message.
        assert n.call(0x15BDF2, RECORD) == 1 and not n.pending
        report['checks'].append('native empty queue returns unavailable')
        assert n.read(0x10000, len(code)) == code
        assert hashlib.sha256((root / CODE_PATH).read_bytes()).hexdigest() == CODE_SHA
        assert hashlib.sha256((root / RAM_PATH).read_bytes()).hexdigest() == RAM_SHA
        report['checks'].append('code copy and original firmware/snapshot hashes unchanged')
        report['accepted'] = True
    except Exception:
        report.update(accepted=False, failure=traceback.format_exc(), recent_pc=n.recent,
                      stopped_pc=hex(n.u.reg_read(UC_ARM_REG_PC)))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    # Reserve the evidence name atomically; failures are retained, never overwritten.
    with args.output.open('x') as stream:
        report = dict(scope=__doc__, boundaries=[
            'Disclosed synthetic typed check-control text, not recorded external artwork.',
            'Original worker constructor slice; modeled storage and OS mutex handles.',
            'Native queue wrappers with explicit modeled OS queue transfer; automatic thread scheduling not executed.',
            'Stop before B011 notification builder; no delivery to a subscriber or visible graphics claimed.',
            'No paired-emulator external admission, vehicle traffic, drawing-provider or 408x132 claim.',
        ])
        try:
            run(args.root, report)
        finally:
            json.dump(report, stream, indent=2)
            stream.write('\n')
    print(json.dumps({k: report[k] for k in ('accepted', 'checks', 'owners')}, indent=2))


if __name__ == '__main__':
    main()
