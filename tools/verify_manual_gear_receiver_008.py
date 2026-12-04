#!/usr/bin/env python3
"""Verify generated gear records and retain the initialized-owner rejection.

Separate native receive/callback fixture, not automatic link delivery or rendered
pixels. Original initialized object and its vtable are read from the snapshot.
The observed owner selects SPA, so direct AC delivery must remain ineffective.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                               UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC)

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('graphics_processor', type=Path)
p.add_argument('initialized_ram', type=Path)
p.add_argument('source_report', type=Path)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
assert not a.output.exists(), 'refusing to overwrite evidence'
gp, ram = a.graphics_processor.read_bytes(), a.initialized_ram.read_bytes()
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(gp) == '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
assert sha(ram) == 'c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a'
source = json.loads(a.source_report.read_text())
assert source['input_sha256'] == '1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'
u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
for start, data in [(0x10000, gp), (0xc60000, ram)]:
    u.mem_map(start, (len(data)+4095)&~4095)
    u.mem_write(start, data)
scratch, end = 0x70000000, 0x7001f000
u.mem_map(scratch, 0x20000)
word = lambda at: struct.unpack('<I', bytes(u.mem_read(at, 4)))[0]
owner = word(word(0x23c7c0))
vtable = word(owner)
assert owner == 0x12121a0 and vtable == 0x59c8dc
assert word(vtable+0x74) == 0x23b48f
spa_selected = bytes(u.mem_read(owner+0x18, 1)) == b'\x01'
assert spa_selected, 'different snapshot selection requires review'
assert bytes(u.mem_read(0x51cb5c+2*0xac, 2)) == b'\x0a\0'
assert bytes(u.mem_read(0x51cb5c+2*0x17f, 2)) == b'\x0a\0'
initial_selected = bytes(u.mem_read(owner+0x1a, 2))
assert struct.unpack('<6I', bytes(u.mem_read(0x492ee8, 24))) == (0x18e018e,12,0,0x1536f7,0x141113,0)
assert word(0x48d040) == 0xd5c894 and word(0x48f900) == 0x14abe3
stop = None
def hook(uc, address, size, unused):
    if address in (end, stop):
        uc.emu_stop()
u.hook_add(UC_HOOK_CODE, hook)
def call(entry, *args):
    for reg, value in zip([UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2], args):
        u.reg_write(reg, value)
    u.reg_write(UC_ARM_REG_SP, scratch+0xf000)
    u.reg_write(UC_ARM_REG_LR, end|1)
    u.emu_start(entry|1, 0, count=10000)
    assert u.reg_read(UC_ARM_REG_PC) in (end, stop)
checks = []
for row in source['records']:
    wire = bytes.fromhex(row['receiver_wire'])
    expected = struct.pack('<4H4B', *row['gear_record'])
    u.mem_write(scratch, wire)
    stop = 0x142388
    call(0x141112, 0, scratch)
    assert u.reg_read(UC_ARM_REG_R0) == 0x39 and u.reg_read(UC_ARM_REG_R1) == 0
    decoded = bytes(u.mem_read(u.reg_read(UC_ARM_REG_R2), 12))
    assert decoded == expected
    stop = None
    # Separately deliver the decoded event to the actual retained widget owner.
    # Do not imply this manually invoked callback proves automatic publication.
    u.mem_write(scratch+0x100, decoded)
    call(0x23c7a8, 0xac, scratch+0x100)
    selected = struct.unpack('<H', bytes(u.mem_read(owner+0x1a, 2)))[0]
    assert bytes(u.mem_read(owner+0x1a, 2)) == initial_selected
    checks.append(dict(can_id=row['can_id'], mode_fixture=row['mode_fixture'],
                       raw=row['raw'], decoded_enum=row['gear_record'][0],
                       retained_widget_enum=selected, direct_ac_ignored=True))
report = dict(gp_sha256=sha(gp), ram_sha256=sha(ram),
              source_report_sha256=sha(a.source_report.read_bytes()),
              descriptor='0x18e', cache_interface=57, hmi_signal='0xac',
              initialized_owner=hex(owner), vtable=hex(vtable), cases=len(checks),
              checks=checks, retained_owner_selects='0x17f via SPA checker',
              wire_record_bytes=12, hmi_ac_bytes=10,
              boundary='Direct AC is ignored by this retained owner; SPA checks counter at byte8 and CRC at byte9, whereas the decoded FP record has counter at byte10 and CRC at byte11. No conversion establishing this fixture chain has been demonstrated.',
              limits='Native decoding and negative direct-callback control on the original initialized gear-widget owner. No automatic scheduler/publication, new pixels, live CAN capture or head-unit read access is claimed.')
a.output.parent.mkdir(parents=True, exist_ok=True)
with a.output.open('x') as f:
    json.dump(report, f, indent=2)
    f.write('\n')
print(json.dumps({k:report[k] for k in ('cases','descriptor','initialized_owner','limits')}))
