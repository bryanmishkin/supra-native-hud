#!/usr/bin/env python3
"""Trace exact 008 coding data through original HUD and cluster profile builders.

Uses original executable instructions and separately identified prepared lab
coding bytes in synthetic RAM. Produces a candidate manifest without writing a
variant image. This is not vehicle coding advice or external routing proof.
"""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

ORIGINAL_SHA = "1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8"
PREPARED_SHA = "4b56d003c0249ddaf1366c95f227001fe5948885ba7127651d409bb68f1c0018"
VARIANT_SHA = "4e418f8d414837c0d4bc200860bf0f9fc03843d2f98d9253f051bc8a8db2a078"


def verify(original_path, prepared_path):
    original, prepared = original_path.read_bytes(), prepared_path.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("Requires exact original 008 function-processor image")
    if hashlib.sha256(prepared).hexdigest() != PREPARED_SHA:
        raise ValueError("Requires the separately identified prepared 008 lab image")
    hits = []
    # The same structural coding-area descriptor used by HMIEmu's rr_bo recipe.
    for match in re.finditer(rb"\xff{7}\x00\x00\x00(..)(..)\x00{6}", original, re.S):
        table = match.end()
        offsets = struct.unpack_from("<12H", original, table)
        size = struct.unpack("<H", match.group(1))[0]
        if offsets[0] == 0 and all(offsets[i] < offsets[i + 1] for i in range(11)) and offsets[-1] < size:
            hits.append((table, size, offsets))
    assert len(hits) == 1
    table, size, offsets = hits[0]
    block = table + 0x2C
    offset = block + offsets[0] + 0x18
    assert (table, block, size, offset) == (0x12D8DC, 0x12D908, 0x5CC, 0x12D920)
    assert prepared[offset] == 0x19
    assert prepared[block + 0x31] == 0x46
    variant = bytearray(prepared)
    variant[offset] &= 0xF8
    assert variant[offset] == 0x18
    assert hashlib.sha256(variant).hexdigest() == VARIANT_SHA
    assert [i for i, (x, y) in enumerate(zip(prepared, variant)) if x != y] == [offset]

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(0, 0x80000)
    cpu.mem_map(0x1000000, (len(original) + 4095) & ~4095)
    cpu.mem_write(0x1000000, original)
    areas = {0: 0x40000, 1: 0x41000, 6: 0x42000}
    for index, ram in areas.items():
        cpu.mem_write(0xF1E4 + index * 4, struct.pack("<I", ram))
        end = offsets[index + 1] if index < 11 else size
        cpu.mem_write(ram, prepared[block + offsets[index]:block + end])
    cpu.mem_write(0x1D79C, struct.pack("<I", 2))  # synthetic HUD profile-controlled mode

    def execute(entry, value=0):
        cpu.reg_write(UC_ARM_REG_SP, 0x70000)
        cpu.reg_write(UC_ARM_REG_LR, 0x30001)
        cpu.reg_write(UC_ARM_REG_R0, value)
        cpu.emu_start(entry | 1, 0x30000, count=10000)
        if cpu.reg_read(UC_ARM_REG_PC) != 0x30000:
            raise RuntimeError(f"Native function failed to return: {entry:#x}")
        return cpu.reg_read(UC_ARM_REG_R0)

    cases = []
    for mode in (0, 1, 2):
        cpu.mem_write(0x1D7A4, bytes([mode]))
        for user_profile in (0, 4):
            cpu.mem_write(0xF4E4, struct.pack("<I", user_profile))
            pair = []
            for coding in (0x19, 0x18):
                cpu.mem_write(areas[0] + 0x18, bytes([coding]))
                source = execute(0x10EADB0)
                execute(0x10EAEB2, source)
                execute(0x10EB742)
                hud = struct.unpack("<I", cpu.mem_read(0x4210, 4))[0]
                cluster = struct.unpack("<H", cpu.mem_read(0x4214, 2))[0]
                # This is the native coding-derived default profile, not the
                # booted lab's separately selected user-profile state0x10575.
                assert source == 0x1540111
                assert hud == 0x105F5
                assert hud & 0x10  # HUD navigation stays selected.
                assert (cluster >> 1) & 1 == int(mode in (0, 2) and bool(coding & 7))
                row = {
                    "cluster_mode": mode, "synthetic_cluster_user_profile": hex(user_profile),
                    "coding_area0_byte_0x18": hex(coding),
                    "hud_input_profile": hex(source), "hud_output_signal4": hex(hud),
                    "cluster_output_signal5": hex(cluster),
                    "cluster_navigation_bit1": (cluster >> 1) & 1,
                }
                cases.append(row)
                pair.append((source, hud, cluster))
            assert pair[0][:2] == pair[1][:2]
            assert (pair[0][2] ^ pair[1][2]) & ~6 == 0

    return {
        "passed": True, "original_function_processor_sha256": ORIGINAL_SHA,
        "prepared_lab_image_sha256": PREPARED_SHA,
        "candidate_variant_sha256": VARIANT_SHA,
        "coding_descriptor": {"table_file_offset": hex(table), "block_file_offset": hex(block),
                              "size": hex(size), "area_offsets": [hex(x) for x in offsets]},
        "candidate_change": {"file_offset": hex(offset), "before": "0x19", "after": "0x18",
                             "byte_count": 1, "meaning": "Clear coding area0 byte0x18 low3 bits."},
        "hud_lab_accommodation_preserved": {"file_offset": "0x12d939", "value": "0x46"},
        "native_entries": {"hud_source": "0x10eadb0", "hud_builder": "0x10eaeb2",
                           "cluster_builder": "0x10eb742", "cluster_setter": "0x10307a8"},
        "cases": cases, "instruction_hooks": 0, "code_patches": 0,
        "variant_written": False, "external_rendering_proved": False, "car_ready": False,
        "scope": "Original native builders with exact prepared lab coding bytes in synthetic RAM. "
                 "The one-byte coding candidate clears cluster profile bit1 in modes0 and2, "
                 "while the coding-derived default HUD profile remains0x105f5 in all12 cases "
                 "and its navigation bit stays set. This default differs from the booted lab's "
                 "selected profile0x10575; no whole-boot profile identity is asserted. It can also clear cluster "
                 "profile bit2. Mode1 already yields bit1 zero. This is a broader synthetic "
                 "cluster-navigation configuration, not a tach-specific app destination or a "
                 "demonstrated user setting. Other coding consumers and real vehicle behavior "
                 "are not evaluated here. No input file is modified.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.original, args.prepared)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: 12 native profile-builder cases; one-byte lab candidate, HUD profile preserved.")
