"""Check CarPlay stream dispatch in an identified, read-only NBT Evo package."""
import argparse
import hashlib
import io
import json
import mmap
import re
import struct
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
import subprocess
import tempfile

HOST_SHA256 = "0e12c12ee972cf078630cd5689681f71da6e21aff12500e23fe3fd6f51d48490"
CONFIG_SHA256 = "1a72fff6d07dd8acfebc018e9c822c474f4169d1f7bc774abf452de1a2a1e36e"


def member(pkg, name, digest):
    marker = f"Name={name};Tag=FIL;CPU=Omap;".encode()
    first = pkg.find(marker)
    if first < 0 or pkg.find(marker, first + 1) >= 0:
        raise ValueError(f"Missing or ambiguous record for {name}")
    start = first + len(marker)
    length = struct.unpack_from("<I", pkg, start + 3)[0]
    data = pkg[start + 9:start + 9 + length]
    if pkg[start] != 4 or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unrecognized {name} record")
    return data


def check_display_property(elf, code, base, arm, functions):
    # Fixed instruction sites in the SHA-256-pinned library. Resolve the
    # comparison key through the two PC-relative loads used by this build.
    def read_word(address):
        return struct.unpack_from("<I", code, address - base)[0]

    got = (0x39670 + read_word(0x39d0c)) & 0xffffffff
    key = (got + read_word(0x39d10) + 0x14 + 8) & 0xffffffff
    section = elf.get_section_by_name(".rodata")
    offset = key - section["sh_addr"]
    if offset < 0 or section.data()[offset:offset + 9] != b"displays\x00":
        raise ValueError("Unexpected platform property key")

    expected = {
        0x39684: "CFEqual", 0x396a0: "CFArrayCreateMutable",
        0x396f4: "AirPlayReceiverSessionScreen_CopyDisplaysInfo",
        0x39750: "CFArrayAppendValue", 0x59cb4: "CFDictionaryCreateMutable",
        0x59d00: "ScreenCopyMain", 0xd5454: "CFArrayGetCount",
        0xd5468: "CFArrayGetValueAtIndex", 0xd54f0: "ScreenCreate",
        0xd553c: "CFArrayAppendValue",
    }
    for address, name in expected.items():
        index = address - base
        inst = next(arm.disasm(code[index:index + 4], address))
        if inst.mnemonic != "bl" or functions.get(int(inst.op_str[1:], 16)) != name:
            raise ValueError(f"Expected {name} at {address:#x}")
    index = 0xd5464 - base
    selection = next(arm.disasm(code[index:index + 4], 0xd5464))
    if (selection.mnemonic, selection.op_str) != ("mov", "r1, #0"):
        raise ValueError("Main-screen selection changed")
    return {"property": "displays", "screen_index_when_registered": 0,
            "success_path_descriptors": 1,
            "verified_call_sites": {hex(k): v for k, v in expected.items()}}


def verify(library, config, qemu):
    elf = ELFFile(io.BytesIO(library))
    sec = elf.get_section_by_name(".text")
    code, base = sec.data(), sec["sh_addr"]
    syms = elf.get_section_by_name(".dynsym")
    symbol = syms.get_symbol_by_name("AirPlayReceiverSessionSetup")[0]
    first, size = symbol["st_value"], symbol["st_size"]
    arm = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    calls = {inst.address: int(inst.op_str[1:], 16)
             for inst in arm.disasm(code[first-base:first-base+size], first)
             if inst.mnemonic == "bl" and inst.op_str.startswith("#0x")}
    plt = elf.get_section_by_name(".plt")["sh_addr"]
    rel = elf.get_section_by_name(".rel.plt")
    functions = {plt + 20 + 12*i: syms.get_symbol(r["r_info_sym"]).name
                 for i, r in enumerate(rel.iter_relocations())}
    if (functions[calls[0x56fb4]] != "CFDictionaryGetInt64" or
            functions[calls[0x57158]] != "AirPlayReceiverSessionScreen_Setup"):
        raise ValueError("Stream type lookup or screen setup call changed")
    # Enter at the return from the type lookup. Execute only the unmodified
    # native switch, then stop at a classified branch before any OS calls.
    entries = {0x57058: "shared audio branch", 0x56ff8: "distinct type-102 branch",
               0x570b0: "screen setup branch", 0x57578: "default / skip branch"}
    observed = {}
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "dispatch.bin"
        # All branch destinations retain their original addresses. Install
        # exit-only observation stubs outside the switch, one per outcome.
        origin = 0x50000
        memory = bytearray(0x8000)
        memory[0x56fb8-origin:0x56ff8-origin] = code[0x56fb8-base:0x56ff8-base]
        outcomes = {}
        for tag, (address, label) in enumerate(entries.items(), start=10):
            # ARM semihosting SYS_EXIT_EXTENDED, with a unique exit status.
            struct.pack_into("<6I", memory, address-origin, 0xe3a00020, 0xe28f1004,
                             0xef123456, 0xeafffffe, 0x20026, tag)
            outcomes[tag] = label
        for stream_type in [100, 101, 102, 103, 109, 110, 111, 112]:
            struct.pack_into("<3I", memory, 0, 0xe3a00000 | stream_type,
                             0xe51ff004, 0x56fb8)
            binary.write_bytes(memory)
            run = subprocess.run([str(qemu), "-M", "versatilepb", "-m", "32M",
                                  "-display", "none", "-monitor", "none", "-serial", "none",
                                  "-nic", "none", "-audio", "none",
                                  "-semihosting-config", "enable=on,target=native",
                                  "-device", f"loader,file={binary},addr={origin},force-raw=on",
                                  "-device", f"loader,addr={origin},cpu-num=0"],
                                 capture_output=True, timeout=8)
            if run.returncode not in outcomes:
                raise RuntimeError(f"QEMU exited {run.returncode}: {run.stderr.decode()[:300]}")
            observed[stream_type] = outcomes[run.returncode]
    if observed.get(110) != entries[0x570b0] or observed.get(111) != entries[0x57578]:
        raise AssertionError(observed)
    descriptor = check_display_property(elf, code, base, arm, functions)
    cfg = config.decode("ascii", errors="strict")
    profiles = [dict(re.findall(r"(?m)^([A-Za-z]+)=([^\r\n]+)", part.split('####')[0]))
                for part in cfg.split("[Screen]")[1:]]
    windows = set()
    for profile in profiles:
        url = urlsplit(profile["VideoURL"])
        query = parse_qs(url.query, strict_parsing=True)
        if ((url.scheme, url.path) != ("screen", "/any")
                or query["dstw"] != [profile["Width"]] or query["dsth"] != [profile["Height"]]
                or query["dstx"] != ["0"] or query["dsty"] != ["0"]):
            raise ValueError("Video destination differs from the screen profile")
        windows.add(tuple(query["winid"]))
    if len(profiles) != 7 or windows != {("1280",)}:
        raise ValueError("Unexpected screen profiles or window IDs")
    return {"package_library_sha256": HOST_SHA256, "config_sha256": CONFIG_SHA256,
            "platform_display_property": descriptor, "profile_video_window_ids": ["1280"],
            "native_stream_dispatch": observed, "screen_profiles": len(profiles),
            "display_uuid_count": len({p["UUID"] for p in profiles}),
            "window_names": sorted({p["WindowName"] for p in profiles}),
            "resolution_options": [[int(p["Width"]), int(p["Height"])] for p in profiles],
            "scope": "Static packaged display descriptor and profiles, emulated native stream-type switch. Type 111 skips screen setup in this path. The whole session, installed head unit, phone and physical video link were not executed."}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("package", type=Path)
    ap.add_argument("--qemu", required=True, type=Path)
    args = ap.parse_args()
    with args.package.open("rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as pkg:
        host = member(pkg, "libconn_carplay.so", HOST_SHA256)
        cfg = member(pkg, "carplay.ini", CONFIG_SHA256)
    print(json.dumps(verify(host, cfg, args.qemu), indent=2))
