#!/usr/bin/env python3
"""Execute the captured HUDTerminal create handler to observed call boundaries.

This verifies head-unit control flow only. Transport, serializers, logging and
pending-call storage are substituted; no receiver or vehicle is contacted.
"""
import argparse
import json
import struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_pip_binding_records import cpu_for, word, CTL, BASE


def verify(path):
    results = []
    for accepted, flush in ((0, 0), (0, 1), (1, 0), (1, 1)):
        cpu = cpu_for(path, CTL)
        owner, record, transport = BASE + 0x1000, BASE + 0x2000, BASE + 0x3000
        word(cpu, owner + 4, transport)
        cpu.mem_write(record + 0x18, struct.pack('<HBBB', 123, 8, 0, 0))
        cpu.mem_write(record + 0x20, bytes([flush]))
        calls = []
        boundaries = {
            0x1282e8: 'log', 0x126f68: 'error_log',
            0x128654: 'add_session', 0xc9e1d8: 'set_type',
            0xc9e180: 'set_variant', 0xc9e128: 'set_name',
            0x127af0: 'send_ack', 0x946ba8: 'store_pending',
            0x127604: 'flush_packetizer', 0x2d9ae0: 'complete_failure',
        }
        def observe(c, address, size, user):
            if address not in boundaries:
                return
            name = boundaries[address]
            args = [c.reg_read(reg) for reg in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)]
            if name not in ('log', 'error_log'):
                calls.append({'call': name, 'args': args})
            c.reg_write(UC_ARM_REG_R0, accepted if name == 'send_ack' else 0)
            c.reg_write(UC_ARM_REG_PC, c.reg_read(UC_ARM_REG_LR))
        cpu.hook_add(UC_HOOK_CODE, observe)
        cpu.reg_write(UC_ARM_REG_R0, owner)
        cpu.reg_write(UC_ARM_REG_R1, record)
        cpu.reg_write(UC_ARM_REG_LR, BASE)
        cpu.emu_start(0x946c04, BASE, count=1000)
        assert cpu.reg_read(UC_ARM_REG_PC) == BASE
        expected = ['add_session', 'set_type', 'set_variant', 'set_name', 'send_ack']
        expected += ['store_pending'] + (['flush_packetizer'] if flush else []) if accepted else ['complete_failure']
        assert [x['call'] for x in calls] == expected
        assert calls[0]['args'][:2] == [transport, 123]
        assert calls[1]['args'][:3] == [transport, 123, 8]
        assert calls[2]['args'][:3] == [transport, 123, 0]
        assert calls[3]['args'][:3] == [transport, 123, record + 0x1c]
        assert calls[4]['args'][:3] == [transport, 123, 6]
        results.append({'accepted_at_substituted_transport': bool(accepted),
                        'flush_requested': bool(flush), 'calls': calls})
    return {'controller_sha256': CTL, 'entry': '0x946c04', 'cases': results,
            'boundaries': 'serializers, transport, pending-call store, completion and logging substituted',
            'receiver_execution': False, 'vehicle_contact': False, 'car_ready': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controller', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = json.dumps(verify(args.controller), indent=2) + '\n'
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
