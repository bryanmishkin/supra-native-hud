#!/usr/bin/env python3
"""Summarize private read-only receiver startup binding observations.

This does not execute firmware, send vehicle traffic, or prove external upload.
"""
import argparse
import collections
import json
import struct
from pathlib import Path


def analyze(path):
    capture = json.loads(path.read_text())
    rows = capture["bindings"]
    providers = collections.Counter()
    callers = collections.Counter()
    targets = []
    for row in rows:
        registers = [int(value, 16) for value in row["regs"]]
        if registers[15] != 0x19FB2E:
            raise ValueError("Observation is not at the provider setter")
        widget = bytes.fromhex(row["widget"])
        provider = bytes.fromhex(row["provider"])
        if len(widget) < 0x30 or len(provider) < 0x30:
            raise ValueError("Truncated widget/provider observation")
        providers[hex(registers[1])] += 1
        callers[hex(registers[14])] += 1
        if struct.unpack_from("<I", widget)[0] == 0x607F20:
            targets.append({
                "widget": hex(registers[0]),
                "provider": hex(registers[1]),
                "provider_vtable": hex(struct.unpack_from("<I", provider, 0x1C)[0]),
                "caller": hex(registers[14]),
            })
    return {
        "observations": len(rows),
        "providers": dict(providers),
        "return_addresses": dict(callers),
        "full_area_testbmp_bindings": targets,
        "external_custom_content_proven": False,
        "limit": "Startup observations only; a shared provider does not establish an external package-registration or image-selection interface.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.capture), indent=2))
