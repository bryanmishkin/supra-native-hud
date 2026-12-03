"""Read the navigation bitmap placements from the archived J29 008 graphics package."""
import argparse
import json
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
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decoded", type=Path)
    parser.add_argument("package_reader", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.decoded, args.package_reader), indent=2))
