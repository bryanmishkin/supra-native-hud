"""Observe shader reads and display copies during an unmodified J29 boot-02 GPU replay."""
import argparse
from collections import Counter
import hashlib
import json
import mmap
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from replay_cluster_background import commands


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("renderer", "run", "report"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--trace-sha256", default="833994e6e88ea29275cefd5cc91785e346ab7fc045a069bae1013a262caf304b")
    args = parser.parse_args()
    sys.path.insert(0, str(args.renderer))
    from vivrender import Gpu

    trace = args.run / "gt.gpu3d"
    with trace.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != args.trace_sha256:
        raise ValueError("GPU trace digest mismatch")

    class Observer(Gpu):
        def sample(self, unit, uv):
            address = self.S(0x2400 + unit * 4)
            size = self.S(0x2040 + unit * 4)
            if (size & 65535, size >> 16) in ((864, 480), (480, 240), (1280, 480)):
                self.display_inputs.add(address)
            self.sampled_sizes.add((address, size & 65535, size >> 16))
            target = self.color_base()
            edge = (address, target)
            if edge not in self.draw_reads:
                self.reads[edge] += 1
                self.draw_reads.add(edge)
                self.events.append(("read", address, target, self.ndraw))
            return super().sample(unit, uv)

        def draw(self, words):
            self.draw_reads = set()
            super().draw(words)

        def resolve(self):
            w = self.S(0x1620) & 65535
            h = self.S(0x1620) >> 16
            if self.S(0x160c) >> 30 & 1:
                h += self.S(0x1704) >> 16
            src = self.S(0x16c0) or self.S(0x1608)
            dst = self.S(0x16e0) or self.S(0x1610)
            copy = not (self.S(0x1678) & 1 or self.S(0x163c) >> 16 & 3)
            if copy and src in self.surf and (w, h) in ((480, 240), (1280, 480)):
                tiled = bool(self.S(0x1604) >> 14 & 1 or self.S(0x1614) >> 31)
                self.events.append(("tiled" if tiled else "linear", src, dst, self.ndraw))
                if not tiled:
                    self.screen_destinations.add((dst, w, h))
            super().resolve()

    gpu = Observer(dict(dis=False, every=10**9, min_height=100, linear_tex=False,
                        nocull=False, flip=True, rot=False, gpu=False))
    marks = json.loads((args.run / "markers.json").read_text())
    report = {}
    with trace.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        offset = 0
        for mark, end in marks.items():
            gpu.display_inputs = set()
            gpu.sampled_sizes = set()
            gpu.screen_destinations = set()
            gpu.events = []
            gpu.reads = Counter()
            commands(gpu, data, offset, end)
            offset = end
            for name, size in [("cluster", (1280, 480)), ("hud", (480, 240))]:
                image = np.uint8(np.clip(gpu.lastby[size][::-1, :, :3], 0, 1) * 255 + 0.5)
                expected = Image.open(args.run / "captures" / f"{mark}-{name}.png").convert("RGB")
                if not np.array_equal(image, np.asarray(expected)):
                    raise ValueError(f"Capture mismatch: {mark}-{name}")
            selected = [e for e in gpu.events if e[0] != "read" or
                        e[1] in gpu.display_inputs]
            report[mark] = {
                "sampled_textures": [[hex(a), w, h] for a, w, h in sorted(gpu.sampled_sizes)],
                "display_buffers": [[hex(a), w, h] for a, w, h in sorted(gpu.screen_destinations)],
                "edges": dict(Counter(f"{k} {a:#x} -> {b:#x}" for k, a, b, _ in selected)),
                "ordered_edges": [[k, hex(a), hex(b), n] for k, a, b, n in selected],
                "shader_read_edges": {f"{a:#x} -> {b:#x}": n for (a, b), n in gpu.reads.items()}}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({"trace_sha256": digest, "stages": report,
                                      "matched_framebuffers": 2 * len(report)}, indent=2) + "\n")


if __name__ == "__main__":
    main()
