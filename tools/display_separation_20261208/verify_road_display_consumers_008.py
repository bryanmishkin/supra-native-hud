#!/usr/bin/env python3
"""Bounded native 008 checks of the two normal RoadInfo display consumers.

Requires the exact unmodified private graphics application. This runs existing
native callbacks with synthetic objects and stops before rendering. It is not
external-ingress proof, a factory-control test, or a deployable routing feature.
"""

import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
    UC_ARM_REG_R2, UC_ARM_REG_SP,
)

IMAGE_SHA256 = "4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e"
IMAGE_SIZE = 12870136
BASE = 0x10000
TABLES = {
    "cluster": (0x5C77FC, "Hmi::Widgets::NaviComingRoad"),
    "base": (0x5C928C, "Hmi::Widgets::NaviComingRoadBase"),
    "hud": (0x5CCE34, "Hmi::Widgets::NaviComingRoadHud"),
}
SHARED_SLOTS = {
    "initialize": (0x64, 0x267AB7),
    "update": (0x6C, 0x267BAF),
    "data_callback": (0x74, 0x267B71),
    "clear": (0x7C, 0x267BED),
    "draw_road_icons": (0x8C, 0x267E37),
    "fit_road_rows": (0x94, 0x267F9B),
    "measure_rows": (0x9C, 0x2681FF),
    "measure_row": (0xA4, 0x268223),
    "set_text": (0xAC, 0x26829F),
    "set_road_data": (0xB4, 0x2682A5),
}
RAM = 0x3000000
OBJECT, NODE, PAYLOAD, DATA = RAM, RAM + 0x2000, RAM + 0x4000, RAM + 0x6000
STACK, STOP = RAM + 0xC000, RAM + 0xF000


def verify(image):
    code = image.read_bytes()
    if len(code) != IMAGE_SIZE or hashlib.sha256(code).hexdigest() != IMAGE_SHA256:
        raise ValueError("Requires the exact original receiver 008 graphics image")

    def word(address):
        return struct.unpack_from("<I", code, address - BASE)[0]

    def string(address):
        return code[address - BASE:].split(b"\0", 1)[0].decode("ascii")

    tables = {}
    for display, (address, expected_name) in TABLES.items():
        name = string(word(word(address + 4) + 4))
        assert name == expected_name
        slots = {}
        for label, (offset, expected) in SHARED_SLOTS.items():
            actual = word(address + offset)
            assert actual == expected, (display, label, hex(actual))
            slots[label] = {"offset": hex(offset), "function": hex(actual)}
        tables[display] = {"vtable": hex(address), "rtti_name": name, "shared_slots": slots}

    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    u.mem_map(BASE, (len(code) + 4095) & ~4095)
    u.mem_write(BASE, code)
    u.mem_map(RAM, 0x10000)

    def put32(address, value):
        u.mem_write(address, struct.pack("<I", value))

    def get32(address):
        return struct.unpack("<I", u.mem_read(address, 4))[0]

    def get16(address):
        return struct.unpack("<H", u.mem_read(address, 2))[0]

    def reset(display):
        u.mem_write(RAM, bytes(0x10000))
        put32(OBJECT, TABLES[display][0])
        put32(OBJECT + 0xC, NODE)
        u.reg_write(UC_ARM_REG_SP, STACK)
        u.reg_write(UC_ARM_REG_LR, STOP | 1)
        u.reg_write(UC_ARM_REG_R0, OBJECT)

    callbacks = []
    for display in ("cluster", "hud"):
        for data_pointer in (0, DATA):
            reset(display)
            u.mem_write(OBJECT + 0x18, struct.pack("<H", 8))
            put32(PAYLOAD, data_pointer)
            u.reg_write(UC_ARM_REG_R1, 0x1BF)
            u.reg_write(UC_ARM_REG_R2, PAYLOAD)
            u.emu_start(0x267B71, STOP, count=100)
            assert u.reg_read(UC_ARM_REG_PC) == STOP
            assert get32(OBJECT + 0x15C) == data_pointer
            assert get32(OBJECT + 0x154) == (DATA + 0x4225C if data_pointer else 0)
            assert get16(OBJECT + 0x18) == (0x48 if data_pointer else 8)
            callbacks.append({
                "display": display, "signal": "0x1bf", "nonnull_data": bool(data_pointer),
                "received_original_pointer": get32(OBJECT + 0x15C) == data_pointer,
                "text_pointer_delta": 0x4225C if data_pointer else None,
                "dirty_flags": hex(get16(OBJECT + 0x18)),
            })
        for signal in (0x1CE, 0x1C2):
            for value in (0, 1, 2, 255):
                reset(display)
                u.mem_write(NODE + 0x36, b"\xa5")
                u.mem_write(PAYLOAD, bytes([value]))
                u.reg_write(UC_ARM_REG_R1, signal)
                u.reg_write(UC_ARM_REG_R2, PAYLOAD)
                u.emu_start(0x267B71, STOP, count=100)
                assert u.reg_read(UC_ARM_REG_PC) == STOP
                visible = bytes(u.mem_read(NODE + 0x36, 1))[0]
                assert visible == int(value == 1)
                callbacks.append({
                    "display": display, "signal": hex(signal), "input_value": value,
                    "road_parent_visible": bool(visible),
                })

    layouts = []
    for display, entry in (("cluster", 0x265EF9), ("hud", 0x26A0A1)):
        assert word(TABLES[display][0] + 0x84) == entry
        for mode in (12, 13, 14):
            reset(display)
            put32(OBJECT + 0x20, mode)
            # Deliberately different synthetic capacities identify the selected
            # mode. They are not measurements of either real display's scene.
            u.mem_write(OBJECT + 0x40, struct.pack("<HH", 123, 36))
            u.mem_write(OBJECT + 0xBC, struct.pack("<HH", 234, 36))
            for index, offset in enumerate((0x28, 0x2C, 0x30, 0x34, 0x38, 0x3C)):
                put32(OBJECT + offset, NODE + index * 0x100)
            u.emu_start(entry, 0x267C56, count=1000)
            assert u.reg_read(UC_ARM_REG_PC) == 0x267C56
            width = 123 if mode == 12 else 234
            expected_node_offsets = (0x2C, 0x30, 0x28) if mode == 12 else (0x38, 0x3C, 0x34)
            expected_array_offsets = (0x6C, 0x44, 0x94) if mode == 12 else (0xE8, 0xC0, 0x110)
            assert get16(OBJECT + 0x138) == get16(OBJECT + 0x13A) == width
            assert [get32(OBJECT + 0x13C + 4 * n) for n in range(3)] == [
                get32(OBJECT + offset) for offset in expected_node_offsets]
            assert [get32(OBJECT + 0x148 + 4 * n) - OBJECT for n in range(3)] == list(expected_array_offsets)
            assert bytes(u.mem_read(OBJECT + 0x158, 1)) == b"\x01"
            layouts.append({
                "display": display, "mode": mode, "synthetic_selected_width": width,
                "node_source_offsets": [hex(x) for x in expected_node_offsets],
                "array_source_offsets": [hex(x) for x in expected_array_offsets],
                "shared_draw_entry": "0x267c56", "layout_flag_0x158": 1,
            })

    return {
        "passed": True, "image_sha256": IMAGE_SHA256, "image_size": IMAGE_SIZE,
        "class_tables": tables, "callback_cases": callbacks, "layout_cases": layouts,
        "instruction_hooks": 0, "code_patches": 0, "external_ingress": False,
        "rendered_pixels": False, "car_ready": False,
        "scope": "Exact native callbacks and layout setup on synthetic objects. Both normal "
                 "RoadInfo display classes share data/visibility callbacks and receive the same "
                 "published road-data pointer. Their native layout overrides select equivalent "
                 "per-mode fields and enter the same draw routine. This does not exclude "
                 "different ancestor visibility, scene dimensions, or factory display controls. "
                 "No HUD-only or cluster-only external routing result is proved here.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.image)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: 20 native callback cases, 6 native layout cases, 3 original class tables.")
