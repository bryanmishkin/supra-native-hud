"""Render the native GPU stream once, saving each display at the recorded stage boundaries."""
import argparse
import json
import mmap
from pathlib import Path
import struct
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hmiemu", type=Path)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.hmiemu / "hmiemu/run"))
    from vivrender import Gpu
    captures = args.run / "captures"
    captures.mkdir(exist_ok=True)
    opt = dict(out=str(captures), dis=False, every=10**9, min_height=100, linear_tex=False,
               nocull=False, rot=False, flip=True, limit=0, tail=0, gpu=False)
    gpu = Gpu(opt)
    names = {(1280, 480): "cluster", (480, 240): "hud"}
    marks = json.loads((args.run/"markers.json").read_text())
    renders = {}
    with (args.run / "gt.gpu3d").open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        offset=0
        for label, end in marks.items():
            while offset + 9 <= end:
                kind, address, count = struct.unpack_from("<cII", data, offset)
                fixed = bool(count >> 31)
                count &= 0x7fffffff
                start = offset + 9
                stop = start + count * (1 if kind == b"M" else 4)
                if stop > end:
                    break
                if kind == b"S":
                    gpu.load(address, struct.unpack_from(f"<{count}I", data, start), fixed)
                elif kind == b"D":
                    gpu.draw(struct.unpack_from(f"<{count}I", data, start))
                elif kind == b"M":
                    gpu.mem[address] = data[start:stop]
                else:
                    raise ValueError(f"Unrecognized marker {kind} at {offset}")
                offset = stop
            for size, screen in names.items():
                gpu.save(gpu.lastby[size], f"{label}-{screen}")
            renders[label] = dict(offset=offset, draws=gpu.ndraw, resolves=gpu.nframe)
            print(label, renders[label], flush=True)
    (captures / "render.json").write_text(json.dumps(renders, indent=2))


if __name__ == "__main__":
    main()
