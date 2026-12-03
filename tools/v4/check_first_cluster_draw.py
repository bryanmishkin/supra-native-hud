"""Measure the projected geometry of stock draws into 1280-pixel cluster targets."""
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


def inspect(renderer, run, digest):
    sys.path.insert(0, str(renderer))
    from vivrender import Gpu

    trace = run / "gt.gpu3d"
    with trace.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError("Unexpected GPU trace")
    counts = Counter()
    first_frame_counts = {}
    stages = {}
    last_geometry = None

    class Observer(Gpu):
        candidate = None

        def sample(self, unit, uv):
            if self.candidate is not None:
                self.candidate["sampled_textures"].add(hex(self.S(0x2400 + 4 * unit)))
            return super().sample(unit, uv)

        def geometry(self, words):
            self.candidate = None
            nonlocal last_geometry
            last_geometry = super().geometry(words)
            return last_geometry

        def ts_cleared(self):
            clear, depth = super().ts_cleared()
            width = (self.S(0x1434) & 0x3ffff) // 4
            if width == 1280:
                # vivrender has executed its vertex shader in these registers
                # before asking for the color clear, but has not rasterized yet.
                _, indices, registers = last_geometry
                pos = registers[indices, self.S(0x810) & 63, :].astype(float)
                xy = (pos[:, :2] / pos[:, 3, None] * [self.F(0xa00), self.F(0xa04)]
                      + [self.F(0xa0c), self.F(0xa10)])
                bounds = tuple(np.concatenate((xy.min(axis=0), xy.max(axis=0))).round(3))
                if clear is not None:
                    counts[(clear, bounds)] += 1
                stats = stages[self.stage]
                stats["draws"] += 1
                if not np.isfinite(xy).all():
                    stats["nonfinite_draws"] += 1
                else:
                    left, right = float(xy[:, 0].min()), float(xy[:, 0].max())
                    span = max(0, min(1280, right) - max(0, left))
                    stats["widest_span"] = max(stats["widest_span"], span)
                    if left <= .5 and right >= 1279.5:
                        self.candidate = {"draw": self.ndraw, "bounds": bounds,
                                          "sampled_textures": set()}
                        stats["edge_candidates"].append(self.candidate)
            return clear, depth

    markers = json.loads((run / "markers.json").read_text())
    gpu = Observer(dict(dis=False, every=10**9, min_height=100, linear_tex=False,
                        nocull=False, flip=True, rot=False, gpu=False))
    offset = 0
    with trace.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as raw:
        for label, end in markers.items():
            gpu.stage = label
            stages[label] = {"draws": 0, "nonfinite_draws": 0, "widest_span": 0,
                             "edge_candidates": []}
            commands(gpu, raw, offset, end)
            for row in stages[label]["edge_candidates"]:
                row["sampled_textures"] = sorted(row["sampled_textures"])
            offset = end
            first_frame_counts[label] = counts.total()
            for screen, size in (("cluster", (1280, 480)), ("hud", (480, 240))):
                rgb = np.uint8(np.clip(gpu.lastby[size][::-1, :, :3], 0, 1) * 255 + .5)
                with Image.open(run / "captures" / f"{label}-{screen}.png") as capture:
                    if not np.array_equal(rgb, np.asarray(capture.convert("RGB"))):
                        raise ValueError(f"Framebuffer mismatch: {label} {screen}")
    return {"trace_sha256": digest, "checked_display_captures": 2 * len(markers),
            "all_draw_stages": stages, "cluster_color_clears": counts.total(), "cumulative_counts": first_frame_counts,
            "first_draws": [{"clear": color, "bounds_gpu_xyxy": bounds, "count": count}
                            for (color, bounds), count in counts.most_common()]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("renderer", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("trace_sha256")
    args = parser.parse_args()
    print(json.dumps(inspect(args.renderer, args.run, args.trace_sha256), indent=2))
