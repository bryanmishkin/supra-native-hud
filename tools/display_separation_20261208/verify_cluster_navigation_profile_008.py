#!/usr/bin/env python3
"""Execute native signal5-to-cluster-navigation publication with synthetic input.

The normal callback and its normal reset entry execute unchanged. Only the
publication observer and one scalar getter are modeled. No external transport,
subscriber dispatch, visual result, vehicle coding, or vehicle operation is proved.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import (
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP,
)

SHA256 = "4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e"
TABLE, S1, S4, S5 = 0x51C05C, 0x2800000, 0x2801000, 0x2802000
CALLBACK, RESET, GUARD = 0x2CCB24, 0x2CCC2A, 0x25BCE6F
STOP, STACK = 0x2A00000, 0x2900800


def verify(path):
    original = path.read_bytes()
    if hashlib.sha256(original).hexdigest() != SHA256:
        raise ValueError("Requires exact original 008 graphics application")
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(0x10000, 0x3000000)
    cpu.mem_write(0x10000, original)
    # Data pointers, not executable instructions, are assigned to synthetic buffers.
    for offset, pointer in ((4, S1), (16, S4), (20, S5)):
        cpu.mem_write(TABLE + offset, struct.pack("<I", pointer))
    publications = []
    getters = {0xED: 0}

    def boundary(uc, address, size, user_data):
        if address == 0x191178:
            signal = uc.reg_read(UC_ARM_REG_R1)
            value = uc.mem_read(uc.reg_read(UC_ARM_REG_R0), 1)[0]
            publications.append([hex(signal), value])
        elif address == 0x191184:
            signal = uc.reg_read(UC_ARM_REG_R1)
            if signal not in getters:
                raise RuntimeError(f"Unmodeled native getter {signal:#x}")
            uc.mem_write(uc.reg_read(UC_ARM_REG_R0), bytes([getters[signal]]))
        else:
            return
        uc.reg_write(UC_ARM_REG_R0, 0)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, boundary, begin=0x191178, end=0x191184)

    def execute(entry, signal=5, pointer=S5):
        cpu.reg_write(UC_ARM_REG_R0, signal)
        cpu.reg_write(UC_ARM_REG_R1, pointer)
        cpu.reg_write(UC_ARM_REG_SP, STACK)
        cpu.reg_write(UC_ARM_REG_LR, STOP | 1)
        cpu.emu_start(entry | 1, STOP, count=10000)
        if cpu.reg_read(UC_ARM_REG_PC) != STOP:
            raise RuntimeError(f"Native function did not return from {entry:#x}")

    cases = []
    for coding_state in ("sparse", "navigation_available"):
        coding = bytearray(128)
        if coding_state == "navigation_available":
            # Source-supported dependencies, deliberately synthetic values.
            coding[0x13] = 1
            coding[0x20] = 4
            coding[0x25] = 0xC0
            coding[0x4D] = 0x10
        cpu.mem_write(S1, bytes(coding))
        for profile5 in (0, 2, 0xFFFD, 0xFFFF):
            cpu.mem_write(S4, struct.pack("<I", 0x10575))
            cpu.mem_write(S5, struct.pack("<H", profile5))
            publications.clear()
            execute(RESET)
            assert cpu.mem_read(GUARD, 1)[0] == 0
            execute(CALLBACK)
            expected = (profile5 >> 1) & 1
            values = dict(publications)
            assert values["0x1da"] == expected
            assert bytes(cpu.mem_read(S4, 4)) == struct.pack("<I", 0x10575)
            assert bytes(cpu.mem_read(S5, 2)) == struct.pack("<H", profile5)
            assert cpu.mem_read(GUARD, 1)[0] == 1
            first_publications = list(publications)
            publications.clear()
            execute(CALLBACK)
            assert publications == []
            cases.append({
                "coding_state": coding_state,
                "input_signal5": hex(profile5), "held_signal4": "0x10575",
                "native_publications": first_publications,
                "cluster_navigation_signal_0x1da": expected,
                "signal4_preserved": True, "signal5_preserved": True,
                "normal_guard_suppresses_second_callback": True,
            })
    lookup_cases = []
    for source, expected in ((0x5C, 4), (0x5D, 5)):
        cpu.mem_write(0x2900000, bytes(4))
        execute(0x3FDC66, source, 0x2900000)
        local = struct.unpack("<I", cpu.mem_read(0x2900000, 4))[0]
        assert cpu.reg_read(UC_ARM_REG_R0) == 1 and local == expected
        lookup_cases.append({"source_id": hex(source), "local_signal": hex(local)})
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA256
    return {
        "passed": True, "image_sha256": SHA256, "cases": cases,
        "native_callback": hex(CALLBACK), "native_guard_reset": hex(RESET),
        "profile_source": {"table": hex(TABLE), "pointer_offset": "0x14", "bit": 1},
        "native_lookup_cases": lookup_cases,
        "graphics_transport_static_trace": {
            "wire_decoder": "0x13fca6", "interface": "0x14", "item": 1,
            "length_bytes": 2, "input_callback": "0x144390", "source_id": "0x5d",
            "lookup": "0x3fdc66", "local_signal": 5,
            "limit": "Lookup executed natively; complete transport not executed by this verifier.",
        },
        "boundaries": {
            "0x191178": "Observe one-byte publications; do not dispatch subscribers.",
            "0x191184": "Return synthetic scalar0 for signal0xed only.",
        },
        "executable_code_patches": 0, "input_file_preserved": True,
        "external_transport_proved": False, "rendered_pixels": False, "car_ready": False,
        "scope": "Native HmiAggrNaviEnable_Process publishes signal0x1da from signal5 bit1. "
                 "The held HUD profile signal4 remains unchanged. All buffers are synthetic; "
                 "no normal input transport, downstream chart, rendered selection, or vehicle "
                 "setting is established by this isolated callback execution.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = verify(args.image)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print("PASS: 8 native signal5 cases, with unchanged signal4 and native guard reset.")
