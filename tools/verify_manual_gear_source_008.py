#!/usr/bin/env python3
"""Offline, pinned Supra 008 gear-source execution. Does not open a device/socket.

Native CAN matching/routing, validation, parsing and gear-record construction run
unchanged. This is a bounded function fixture, not a booted receiver or live-car
mapping. The fixture supplies RAM, selected source mode and enabled checksum/
counter monitoring; OS critical sections and task notification are inert.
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

FP_SHA = '1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'
BASE, SCRATCH, END, STATE = 0x1000000, 0x2000000, 0x2010000, 0x1a02b4c
REGS = [UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3]


class Native:
    def __init__(self, data):
        self.data = data
        self.u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        for address, length in [(BASE, (len(data)+4095)&~4095), (0, 0x20000),
                                (0x1a00000, 0x30000), (SCRATCH, 0x20000)]:
            self.u.mem_map(address, length)
        self.u.mem_write(BASE, data)
        self.stop = None
        self.boundaries = {}
        self.u.hook_add(UC_HOOK_CODE, self.hook)

    def read(self, address, count):
        return bytes(self.u.mem_read(address, count))

    def write(self, address, data):
        self.u.mem_write(address, data)

    def word(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]

    def putword(self, address, value):
        self.write(address, struct.pack('<I', value))

    def hook(self, uc, address, size, unused):
        if address in (END, self.stop):
            uc.emu_stop()
        elif address in (0x104596c, 0x10459d0, 0x1045a20, 0x1045a7c, 0x10471b0):
            # Critical-section / OS SetEvent boundary, never a data validator.
            key = hex(address)
            self.boundaries[key] = self.boundaries.get(key, 0)+1
            if address == 0x10471b0:
                uc.reg_write(UC_ARM_REG_R0, 0)
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
        elif address == 0x10060aa:
            raise AssertionError(('native development error',
                                  [uc.reg_read(r) for r in REGS]))

    def call(self, entry, *args):
        for reg, value in zip(REGS, args):
            self.u.reg_write(reg, value)
        self.u.reg_write(UC_ARM_REG_SP, SCRATCH+0xf000)
        self.u.reg_write(UC_ARM_REG_LR, END|1)
        self.u.emu_start(entry|1, 0, count=1000000)
        assert self.u.reg_read(UC_ARM_REG_PC) in (END, self.stop)
        return self.u.reg_read(UC_ARM_REG_R0)

    def packet(self, can_id, raw, counter=1, mode=0):
        payload = bytearray([0, counter, 0, 0, 0, raw, 0, 0] if can_id == 0xf3
                            else [0, (raw << 4)|counter, mode, 0, 0])
        self.write(SCRATCH+0x100, bytes(payload))
        seed = 0xa6 if can_id == 0xf3 else 0x39
        payload[0] = self.call(0x10d31b0, seed, SCRATCH+0x101, len(payload)-1)
        self.write(SCRATCH+0x100, bytes(payload))
        return bytes(payload)


def verify(data):
    assert hashlib.sha256(data).hexdigest() == FP_SHA
    n = Native(data)
    n.call(0x1107a6e, 0x1157b60)  # Actual CanIf_Init, including signature checks.
    assert n.read(0x1b25a, 1) == b'\x01' and n.word(0x10f2c) == 0x1158a04
    n.call(0x1104920, 0x1156a24)  # Actual PduR_Init, including signature checks.
    assert n.word(0x10128) == 1
    routes = []
    for can_id, index, handle, pdu, callback, parser, length in [
        (0xf3, 97, 50, 107, 0x110132d, 0x10d6802, 8),
        (0x3fd, 19, 52, 31, 0x1101351, 0x10d6576, 5),
    ]:
        row = 0x1158a04+28*index
        assert n.word(row) == can_id and n.word(row+8) == handle
        # Native identifier/type predicate: wrong ID and wrong type both fail.
        assert n.call(0x1108bce, index, can_id, 1, SCRATCH) == 0
        assert struct.unpack('<H', n.read(SCRATCH, 2))[0] == index
        assert n.call(0x1108bce, index, can_id^1, 1, SCRATCH) != 0
        assert n.call(0x1108bce, index, can_id, 0, SCRATCH) != 0
        n.stop = 0x1040ba0
        n.call(0x11087c6, index, length, SCRATCH+0x100)
        assert n.u.reg_read(UC_ARM_REG_R0) == pdu
        pdu_info = n.u.reg_read(UC_ARM_REG_R1)
        assert n.word(pdu_info) == SCRATCH+0x100
        assert struct.unpack('<H', n.read(pdu_info+4, 2))[0] == length
        n.stop = None
        # Com configuration binds the PDU to its protected-call wrapper.
        com_row = 0x115bb50+pdu*48
        cb_index = struct.unpack('<H', n.read(com_row+0x24, 2))[0]
        assert n.word(0x112bd88+4*cb_index) == callback
        # Execute wrapper to OS protection boundary; inspect its real call record.
        n.stop = 0x111f3b2
        n.call(callback, pdu, SCRATCH+0x100)
        record = n.u.reg_read(UC_ARM_REG_R1)
        assert n.u.reg_read(UC_ARM_REG_R0) == 8
        assert n.word(record+8) == parser|1
        assert n.word(record+4) == SCRATCH+0x100
        n.stop = None
        routes.append(dict(can_id=hex(can_id), canif_index=index,
                           pdur_handle=handle, com_pdu=pdu,
                           callback=hex(callback), parser=hex(parser), length=length))

    checks, rows, negative = 0, [], []
    for can_id, parser, message, monitor, source in [
        (0xf3, 0x10d6802, 0x2f, (0x12f, 0x130), 0x3fad),
        (0x3fd, 0x10d6576, 0x35, (0x144, 0x145), 0x3ef9),
    ]:
        for mode in ([0] if can_id == 0xf3 else range(4)):
            n = Native(data)
            # Explicit isolated preconditions, not measured physical coding.
            for signal in monitor:
                n.write(0x1a02b88+signal, b'\x01')
            n.putword(0xf1e4, SCRATCH+0x1000)
            n.putword(0xf1f0, SCRATCH+0x2000)
            n.write(SCRATCH+0x1016, bytes([0 if can_id == 0xf3 else 1]))
            n.write(SCRATCH+0x2003, b'\x70\x07')
            n.write(SCRATCH+0x201a, b'\x78')
            n.call(0x10d23cc)  # Real configuration selection; no source flag write.
            status = 10 if can_id == 0xf3 else 5
            n.write(0x3fb7, bytes([status]))
            n.write(0x3fbc, bytes([status]))
            n.call(0x10d24e0)  # Real runtime eligibility from disclosed statuses.
            assert n.word(STATE+4) == (1 if can_id == 0xf3 else 0x78)
            for raw in range(64 if can_id == 0xf3 else 16):
                n.write(0x1a0338c+message, b'\x00')
                packet = n.packet(can_id, raw, mode=mode)
                assert n.call(parser, 0, SCRATCH+0x100) == 1
                assert n.read(source, 1)[0] == raw
                n.call(0x10d2630 if can_id == 0xf3 else 0x10d26a0)
                n.call(0x10d2bae)
                record = list(struct.unpack('<4H4B', n.read(0x5a30, 12)))
                if can_id == 0xf3 and 5 <= raw <= 13:
                    assert record[:4] == [raw+95, raw+95, 0, raw-4]
                if can_id == 0x3fd and mode in (0, 2) and 1 <= raw <= 9:
                    enum = raw+(99 if mode == 0 else 59)
                    assert record[:4] == [enum, enum, 0, raw]
                # Verify aggregate record CRC with the unchanged native routine.
                n.write(SCRATCH+0x400, n.read(0x5a30, 12))
                assert n.call(0x10d31b0, 0x23, SCRATCH+0x400, 11) == record[-1]
                n.call(0x106fedc, 0x5a30, SCRATCH+0x500)
                wire = n.read(SCRATCH+0x500, 12)
                assert wire == struct.pack('>4H4B', *record)
                rows.append(dict(can_id=hex(can_id), mode_fixture=mode, raw=raw,
                                 packet=packet.hex(), gear_record=record, receiver_wire=wire.hex()))
                checks += 1
            before = n.read(source, 1)
            n.packet(can_id, 7, mode=mode)  # Counter still 1: different data rejected.
            assert n.call(parser, 0, SCRATCH+0x100) == 0
            assert n.read(source, 1) == before
            bad = bytearray(n.packet(can_id, 6, counter=2, mode=mode))
            bad[0] ^= 1
            n.write(SCRATCH+0x100, bytes(bad))
            assert n.call(parser, 0, SCRATCH+0x100) == 0
            assert n.read(source, 1) == before
            # Valid new counter updates the source after both failed controls.
            n.packet(can_id, 6, counter=2, mode=mode)
            assert n.call(parser, 0, SCRATCH+0x100) == 1
            assert n.read(source, 1) == b'\x06'
            negative.append(dict(can_id=hex(can_id), mode_fixture=mode,
                                 repeated_counter_rejected=True, bad_crc_rejected=True,
                                 subsequent_valid_update=True, os_boundaries=n.boundaries))
    return dict(input_sha256=FP_SHA, routes=routes, parser_cases=checks,
                records=rows, validation_controls=negative,
                result='Two native gear source fields and numeric conversion verified.',
                limits=[
                    'Synthetic CAN payloads; neither field has per-gear original-car validation.',
                    'Native CanIf and PduR execution stops at Com reception. Com-to-wrapper is a pinned configuration edge.',
                    'Wrapper execution stops at protected-call service8; parser execution is a separate native call.',
                    'Coding bytes and prerequisite status inputs are disclosed fixtures; source eligibility is calculated by original init/update code. Checksum/counter monitoring is explicitly enabled.',
                    'No protected OS dispatch, hardware CAN receipt, complete boot or pixel rendering is claimed.',
                    'This identifies receiver inputs, not head-unit access or physical sender ECU identity.',
                ])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('function_processor', type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    if a.output.exists():
        p.error('refusing to overwrite evidence')
    report = verify(a.function_processor.read_bytes())
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps({k: report[k] for k in ('result', 'parser_cases', 'routes')}))


if __name__ == '__main__':
    main()
