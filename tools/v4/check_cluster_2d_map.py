"""Read the navigation bitmap placements from the archived J29 008 graphics package."""
import argparse
import json
import re
import struct
import sys
from pathlib import Path


def inspect(decoded, reader):
    sys.path.insert(0, str(reader))
    from audit_composition import parse

    package = (decoded / "5ffe-d9820000-flash.bin").read_bytes()
    names, records, stats = parse(package)
    if stats["sha256"] != "4a8ba6338e9f316cb8fdd7e8d083f0e6775f47193b205c9abd8a8d06269a34f0":
        raise ValueError("Unexpected 008 graphics package")
    prefix = "Imports#ki#ki_Navi#ki_NaviPiP#"
    scene = records[0x981, prefix + "ki_NaviPiP"]

    def node(offset, kind, name):
        size, observed_kind, key = struct.unpack_from("<3I", scene, offset)
        if observed_kind != kind or names.get(key) != name or offset + size > len(scene):
            raise ValueError(f"Unexpected scene record at {offset:#x}")
        return scene[offset:offset + size]

    view = node(0x5c, 0x984, "DocumentView")
    result = {"view_size": struct.unpack_from("<2f", view, 0x58), "children": {}}
    for offset, label in [(0x180, "Placeholder"), (0x278, "Mask")]:
        child = node(offset, 0x987, "ki_NaviPiP_" + label)
        key = prefix + "ki_navipip_" + label.lower()
        if ("/Bitmap:" + key).encode() + b"\x00" not in child:
            raise ValueError(f"Missing bitmap reference for {label}")
        size = struct.unpack_from("<2f", child, 0x30)
        bitmap_size = struct.unpack_from("<2I", records[0x7, key], 4)
        if size != bitmap_size:
            raise ValueError(f"Scene and bitmap dimensions differ for {label}")
        result["children"][label] = {"position": struct.unpack_from("<2f", child, 0xc),
                                     "scale": struct.unpack_from("<2f", child, 0x18),
                                     "size": bitmap_size}
    # The window descriptors and render targets live in NOR. Check each
    # descriptor's target reference against the target's own window reference.
    nor = (decoded / "5ffc-dd400000-flash.bin").read_bytes()[0x80000:]
    nor += b"".join((decoded / f"5ffc-dd{i}00000-flash.bin").read_bytes() for i in "56789")
    nor_names, nor_records, nor_stats = parse(nor)
    if nor_stats["sha256"] != "db767b82a528e85c16a290ecd6ee2bf77a8ac2823d2a0dce72807514c3adac6a":
        raise ValueError("Unexpected 008 NOR graphics package")
    if any(kind in (0x2202, 0x2203) for kind, name in records):
        raise ValueError("Unexpected window or render-target record in the NAND package")
    result["packaged_windows"] = {}
    for (kind, name), window in nor_records.items():
        if kind != 0x2202:
            continue
        count, key = struct.unpack_from("<2I", window, 16)
        target_name = nor_names[key]
        target = nor_records[0x2203, target_name]
        if count != 1 or nor_names[struct.unpack_from("<I", target, 8)[0]] != name:
            raise ValueError(f"Unexpected target binding for {name}")
        camera_paths = [s.decode("ascii") for s in re.findall(rb"/Scene[^\x00]+", target)]
        result["packaged_windows"][name] = {"size": struct.unpack_from("<2I", window, 4),
                                            "target": target_name, "camera_paths": camera_paths}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decoded", type=Path)
    parser.add_argument("package_reader", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.decoded, args.package_reader), indent=2))
