"""Replay a pinned J29 factory frame with a host-supplied cluster underlay."""
import argparse
import copy
import hashlib
import json
import mmap
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image, ImageOps


def commands(gpu, data, start, end):
    offset = start
    while offset < end:
        kind, address, count = struct.unpack_from("<cII", data, offset)
        fixed = bool(count >> 31)
        count &= 0x7fffffff
        start = offset + 9
        offset = start + count * (1 if kind == b"M" else 4)
        if offset > end:
            raise ValueError("Incomplete trace command")
        if kind == b"M":
            gpu.mem[address] = data[start:offset]
        elif kind == b"S":
            gpu.load(address, struct.unpack_from(f"<{count}I", data, start), fixed)
        elif kind == b"D":
            gpu.draw(struct.unpack_from(f"<{count}I", data, start))
        else:
            raise ValueError(kind)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("vivrender_directory", "receiver_run", "source_frames", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.vivrender_directory))
    from vivrender import Gpu

    # These are complete command boundaries in the pinned boot. Start directly
    # after a HUD resolve, then replay the next whole factory cluster/HUD cycle.
    begin, end = 8194712, 8288191
    trace = args.receiver_run / "gt.gpu3d"
    identity = "833994e6e88ea29275cefd5cc91785e346ab7fc045a069bae1013a262caf304b"
    with trace.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != identity:
            raise ValueError("This frame selection belongs to a different trace")

    class UnderlayGpu(Gpu):
        background = None
        insertions = 0

        def draw(self, words):
            if self.ndraw == 1989 and self.background is not None:
                width = (self.S(0x1434) & 0x3ffff) // 4
                if width != 1280:
                    raise ValueError("Unexpected cluster target")
                # Apply the pending factory clear ahead of the first gauge draw.
                self.ts_cleared()
                surface = self.surface(self.color_base(), width, 480)
                surface[:480, :, :3] = self.background[::-1]
                surface[:480, :, 3] = 1
                self.insertions += 1
            super().draw(words)

    def capture(gpu, size):
        linear = gpu.lastby[size][::-1, :, :3]
        return np.uint8(np.clip(linear, 0, 1) * 255 + 0.5)

    options = dict(dis=False, every=10**9, min_height=100, linear_tex=False,
                   nocull=False, flip=True, rot=False, gpu=False)
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    paths = sorted(args.source_frames.glob("frame-*.png"))
    if not paths:
        raise ValueError("No recorded map frames")
    cluster_size, hud_size = (1280, 480), (480, 240)
    expected = {size: np.array(Image.open(args.receiver_run / "captures" /
                f"baseline-{label}.png").convert("RGB"))
                for size, label in [(cluster_size, "cluster"), (hud_size, "hud")]}
    regions = {"speed": (125, 194, 280, 285), "tachometer": (398, 0, 790, 190),
               "refuel": (768, 390, 1068, 468), "ready": (672, 333, 784, 383)}
    anchors = {}
    for name, (x, y, right, bottom) in regions.items():
        region = expected[cluster_size][y:bottom, x:right]
        anchors[name] = region.max(axis=2) == 255
        if not anchors[name].any():
            raise ValueError(f"No saturated factory pixels in {name}")
    frames, checks = [], []
    transitions = []
    previous = None
    with trace.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        seed = UnderlayGpu(options)
        seed.skip = True
        commands(seed, data, 0, begin)
        seed.skip = False
        # Each trial starts from the same captured state, including the final control.
        for path in [None, *paths, None]:
            gpu = copy.deepcopy(seed)
            if path:
                with Image.open(path) as source:
                    # Uniform low brightness keeps factory white and amber legible.
                    mapped = ImageOps.fit(source.convert("RGB"), cluster_size, method=Image.Resampling.LANCZOS)
                gpu.background = np.asarray(mapped, dtype=np.float32) * (0.34 / 255)
            commands(gpu, data, begin, end)
            image = capture(gpu, cluster_size)
            hud_diff = np.any(capture(gpu, hud_size) != expected[hud_size], axis=2)
            changed = np.any(image != expected[cluster_size], axis=2)
            if hud_diff.any() or (not path and changed.any()):
                raise ValueError(f"Factory control mismatch {changed.sum()} cluster, {hud_diff.sum()} HUD")
            if path:
                if gpu.insertions != 1:
                    raise ValueError("Underlay insertion missed the active cluster target")
                # Compare opaque bright factory detail separately from antialiased edges.
                bright = expected[cluster_size].max(axis=2) >= 180
                delta = np.abs(image.astype(int) - expected[cluster_size].astype(int)).max(axis=2)
                for name, (x, y, right, bottom) in regions.items():
                    if np.any(changed[y:bottom, x:right] & anchors[name]):
                        raise ValueError(f"{name} foreground pixels changed in {path.name}")
                if previous is not None:
                    transitions.append(int(np.any(image != previous, axis=2).sum()))
                previous = image
                checks.append(dict(source=path.name, changed_pixels=int(changed.sum()),
                                   edge_columns=[int(changed[:, x].sum()) for x in (0, 1279)],
                                   hud_differences=int(hud_diff.sum()),
                                   bright_detail_max_change=int(delta[bright].max()),
                                   bright_detail_count=int(bright.sum())))
                frames.append(Image.fromarray(image))
    if not all(min(item["edge_columns"]) > 0 for item in checks):
        raise ValueError("Background did not reach both edges")
    if not transitions or min(transitions) == 0:
        raise ValueError("Missing map motion")
    filename = "v4-full-width-map.webp"
    frames[0].save(output / filename, save_all=True, append_images=frames[1:], duration=200, loop=0, lossless=True, method=4)
    frames[0].save(output / "first-frame.png")
    (output / "checks.json").write_text(json.dumps(dict(trace_sha256=identity,
        frame_range=[begin, end], cluster_size=cluster_size, factory_control_verified=True,
        independent_no_map_control_repeated=True,
        foreground_anchor_counts={k: int(v.sum()) for k, v in anchors.items()},
        consecutive_changed_pixels=transitions, checks=checks), indent=2)+"\n")
    print(f"{len(frames)} frames, {filename}", flush=True)


if __name__ == "__main__":
    main()
