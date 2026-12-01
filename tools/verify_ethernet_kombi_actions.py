#!/usr/bin/env python3
"""Execute three captured Ethernet-Kombi command adapters to send boundaries.

Uses only the hash-pinned head-unit ELF. Serializers and transport are observed
substitutions, not a receiver emulator or a vehicle interface.
"""
import argparse
import json
import struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_PC, UC_ARM_REG_LR
from verify_pip_binding_records import cpu_for, word, CTL, BASE


def verify(path):
    results = []
    actions = (
        (0x20, 0x33d60c, 0x345368, 'StandardCCMessage', 6, 0xec0),
        (0x6c, 0x33d604, 0x345234, 'RouteDestinationElectricHybrid', 8, 0x3380),
        (0xa8, 0x33d3a4, 0x3450f8, 'RangeMapInformation', 8, 0x35c4),
    )
    for slot, thunk, entry, name, field_count, command_offset in actions:
        for connected in (False, True):
            cpu = cpu_for(path, CTL)
            owner, implementation, record, transport = [BASE + n for n in (0x1000, 0x2000, 0x3000, 0x4000)]
            assert struct.unpack('<I', cpu.mem_read(0xee1518 + slot, 4))[0] == thunk
            word(cpu, owner + 0xc, implementation)
            word(cpu, implementation + 0x18, transport)
            cpu.mem_write(transport + 0x32, struct.pack('<H', 7 if connected else 0xffff))
            cpu.mem_write(record, bytes(range(64)))
            calls = []
            boundaries = {0x128b88: 'byte_field', 0x12a64c: 'word_field',
                          0x1295b4: 'send', 0x12914c: 'log'}

            def observe(c, address, size, user):
                if address not in boundaries:
                    return
                kind = boundaries[address]
                if kind != 'log':
                    calls.append({'kind': kind, 'destination_offset': c.reg_read(UC_ARM_REG_R0) - transport,
                                  'value': c.reg_read(UC_ARM_REG_R1)})
                c.reg_write(UC_ARM_REG_R0, 0)
                c.reg_write(UC_ARM_REG_PC, c.reg_read(UC_ARM_REG_LR))

            cpu.hook_add(UC_HOOK_CODE, observe)
            cpu.reg_write(UC_ARM_REG_R0, owner)
            cpu.reg_write(UC_ARM_REG_R1, record)
            cpu.reg_write(UC_ARM_REG_LR, BASE)
            cpu.emu_start(thunk, BASE, count=1000)
            assert cpu.reg_read(UC_ARM_REG_PC) == BASE
            fields = [c for c in calls if c['kind'] != 'send']
            sends = [c for c in calls if c['kind'] == 'send']
            assert len(fields) == field_count
            assert sends == ([{'kind': 'send', 'destination_offset': command_offset, 'value': 0}] if connected else [])
            results.append({'name': name, 'slot': hex(slot), 'entry': hex(entry),
                            'connected_fixture': connected, 'calls': calls})
    return {'controller_sha256': CTL, 'cases': results,
            'scope': 'Three command adapters reached through the concrete Ethernet-Kombi vtable. Other slots are not executed here. Field serializers, send and logging are substituted.',
            'full_area_custom_content_proven': False, 'vehicle_contact': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controller', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(verify(args.controller), indent=2) + '\n')
