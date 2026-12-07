#!/usr/bin/env python3
"""Create a disposable Supra-0095 HMI coding fixture; never edits its input.

This is representative F32/ID6-light emulator configuration, NOT captured car
coding. It supplies the absent sysetpage context through this library's native
default-page reader, then selects features from its own checked descriptors.
No menu-loader, XML, action, rendering or assertion implementation is replaced.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SOURCE_SHA = "2bce4ed3f22b87f9eeea9b104d9674d5e13da9ac031a81203215a6254973036b"
# Each descriptor was traced in the exact library: page at +8, inclusive byte
# bounds at +10/+12, mask/value at +16/+17, feature ID at +20, name at +24.
FEATURES = [
    ("va_HMI_ID_VERSION_id6_light", 0x9A5D0, 0xCA8),
    ("va_BAUREIHE_F32", 0xA98AC, 0x552),
    ("va_PRODUKTLINIE_35up", 0xAAE0C, 0xA53),
    ("va_LANGUAGE_ENGLISH_US_master", 0xAFE34, 0x796),
    ("va_DISPLAY_SIZE_RESOLUTION_10_25_1440x540", 0xAEC34, 0xA5C),
    ("va_CID_DISPLAY_RES_1440_540", 0xAC0C0, 0x638),
    ("va_A4A_REMOTE_APPS", 0x9E14C, 0x1A0),
    ("va_ENTWICKLER_MENUE", 0xAEACC, 0x709),
]
# Native CDsiBinaryStream::readCodingBlock switch at 0x688c8.
PAGE_KEYS = {0x3000: 7, 0x3004: 12, 0x3005: 3, 0x3006: 9, 0x3007: 8, 0x300C: 16}
# Native HUD page gate: HMI 0x8aa978 -> application variant 0xc788 ->
# IVA 0x5209 -> VA 0xb13. The second feature exposes the original checkbox
# (focus 699), which is the settings entry's insertion anchor.
HUD_FEATURES = [
    ("va_HUD_VERBAUT", 0xB6E48, 0xB13),
    ("va_HUD_CB_EIN_AUS", 0xB725C, 0xB19),
]
TABLE = 0xDCC50  # recovered from native lookup at 0x71768, not old BMW offsets


def sha(data):
    return hashlib.sha256(data).hexdigest()


def create(source, hud_settings=False):
    if sha(source) != SOURCE_SHA:
        raise ValueError("Unexpected coding library; fixture is exact-version only")
    result = bytearray(source)
    changes = []

    def file_offset(address, size=1):
        phoff = struct.unpack_from("<I", source, 28)[0]
        phentsize, phnum = struct.unpack_from("<HH", source, 42)
        for i in range(phnum):
            kind, offset, va, _, filesz, _, _, _ = struct.unpack_from("<8I", source, phoff + i * phentsize)
            if kind == 1 and va <= address and address + size <= va + filesz:
                return offset + address - va
        raise ValueError(f"Address outside file-backed native segments: {address:#x}")

    def change(offset, expected, replacement, purpose):
        if bytes(result[offset:offset + len(expected)]) != expected:
            raise ValueError(f"Unexpected input at {offset:#x}")
        if len(expected) != len(replacement):
            raise ValueError("Overlay cannot resize input")
        result[offset:offset + len(expected)] = replacement
        changes.append(dict(offset=hex(offset), before=expected.hex(),
                            after=replacement.hex(), purpose=purpose))

    # Native path still constructs/opens CDsiBinaryStream and reads native
    # default pages. These two changes model the absent vehicle coding service.
    change(0x65578, bytes.fromhex("1600000a"), bytes.fromhex("0000a0e1"),
           "Allow native stream construction when sysetpage attachment is absent")
    change(0x690C4, bytes.fromhex("f0452de9e0409fe5"), bytes.fromhex("0100a0e31eff2fe1"),
           "SysetPageGetSh_getBuffer returns native use-default-pages status 1")
    for name, descriptor, feature_id in FEATURES + (HUD_FEATURES if hud_settings else []):
        page, first, last = struct.unpack_from("<HHH", source, descriptor + 8)
        mask, value = source[descriptor + 16:descriptor + 18]
        actual_id, name_pointer = struct.unpack_from("<II", source, descriptor + 20)
        name_offset = file_offset(name_pointer, len(name) + 1)
        if actual_id != feature_id or source[name_offset:name_offset + len(name) + 1] != name.encode() + b"\0":
            raise ValueError(f"Descriptor mismatch: {name}")
        if first != last or page not in PAGE_KEYS or not mask:
            raise ValueError(f"Unsupported feature layout: {name}")
        key = PAGE_KEYS[page]
        actual_key, packed_size, data = struct.unpack_from("<III", source, file_offset(TABLE + 12 * (key - 1), 12))
        if actual_key != key or first >= (packed_size & 0xFFFF):
            raise ValueError(f"Default-page mismatch: {name}")
        shift = (mask & -mask).bit_length() - 1
        if (value << shift) & ~mask:
            raise ValueError(f"Value exceeds mask: {name}")
        offset = file_offset(data + first)
        old = bytes(result[offset:offset + 1])
        new = bytes([(old[0] & ~mask) | (value << shift)])
        change(offset, old, new, name)
        changes[-1].update(descriptor=hex(descriptor), feature_id=hex(feature_id),
                           page=hex(page), key=key, byte=first, mask=hex(mask), value=value)
    return bytes(result), changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--hud-settings", action="store_true",
                        help="Model HUD-installed coding and the native HUD checkbox in this disposable fixture")
    args = parser.parse_args()
    if args.output.exists() or args.manifest.exists():
        parser.error("Refusing to overwrite an output or evidence manifest")
    original = args.source.read_bytes()
    result, changes = create(original, args.hud_settings)
    manifest = dict(source_sha256=sha(original), output_sha256=sha(result), changes=changes,
                    scope="Disposable emulator F32/ID6-light fixture; not actual Supra coding or a vehicle package",
                    native_menu_verified=False, physical_changes=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(result)
    with args.manifest.open("x") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    if args.source.read_bytes() != original:
        raise RuntimeError("Input changed during generation")
    print(json.dumps(dict(output=str(args.output), sha256=sha(result), changes=len(changes))))


if __name__ == "__main__":
    main()
