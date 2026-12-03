"""Verify warning onset and speed changes during an offline full-width underlay replay."""
import argparse
import hashlib
import json
import mmap
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageOps

from replay_cluster_background import commands


def pixels(surface):
    return np.uint8(np.clip(surface[::-1, :, :3], 0, 1) * 255 + .5)


def warning_interior(out, stages):
    # The following interior covers the amber pump, both white text lines and
    # their opaque black backing. Capture numbers are 1-based display resolves.
    check_frames = {"before_warning": 1, "warning_onset": 2,
                    "settled_warning": stages["baseline"],
                    "speed_raised": stages["redraw-speed-30"],
                    "speed_returned": stages["redraw-speed-0"]}
    interior_counts = {}
    for label, index in check_frames.items():
        name = f"cluster-{index:03d}.png"
        with Image.open(out / "reference" / name) as normal, Image.open(out / name) as underlay:
            box = (781,394,1052,465)
            normal_box = np.asarray(normal.crop(box))
            underlay_box = np.asarray(underlay.crop(box))
            interior_counts[label] = int(np.any(normal_box != underlay_box, axis=2).sum())
    if not interior_counts["before_warning"] or any(interior_counts[k] for k in check_frames if k != "before_warning"):
        raise ValueError(f"Warning interior was not preserved at onset or speed changes: {interior_counts}")
    return {"rectangle_xyxy": [781,394,1052,465],
                                  "changed_pixels": interior_counts}


def tach_transition(out, stages):
    labels = ("motion-first", "redraw-rpm-3500", "redraw-rpm-0")
    controls, overlays = [], []
    for label in labels:
        name = f"cluster-{stages[label]:03d}.png"
        for folder, images in ((out / "reference", controls), (out, overlays)):
            with Image.open(folder / name) as image:
                images.append(np.array(image.convert("RGB")))
    # The two rectangles enclose the factory needle at the held high and
    # returned low settings. A bright-to-dark control comparison excludes
    # ticks, the fixed scale, READY and the map panel.
    records = []
    for i, box in enumerate(((423, 158, 598, 235), (611, 285, 663, 447))):
        x, y, right, bottom = box
        before, after = (im[y:bottom, x:right] for im in controls[i:i+2])
        overlay = overlays[i+1][y:bottom, x:right]
        needle = (before.max(axis=2) < 16) & (after.min(axis=2) >= 128)
        if not np.any(needle):
            raise ValueError(f"No new bright needle pixels in {box}")
        levels = overlay[needle].min(axis=1).astype(int)
        stock = after[needle].min(axis=1).astype(int)
        records.append({"from": labels[i], "to": labels[i+1], "rectangle_xyxy": box,
                        "new_bright_needle_pixels": int(needle.sum()),
                        "still_bright_with_map": int((levels >= 128).sum()),
                        "min_overlay_minus_stock": int((levels - stock).min()),
                        "max_overlay_minus_stock": int((levels - stock).max())})
    return {"transitions": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("renderer", "run", "motion_inputs", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--trace-sha256", default="5a7a1285c86d49d5d73a49a4ac2fb895e10705eb4d76da5ae72e89f5cec62408")
    args = parser.parse_args()
    sys.path.insert(0, str(args.renderer))
    from vivrender import Code, Gpu, run_shader

    trace = args.run / "gt.gpu3d"
    with trace.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != args.trace_sha256:
        raise ValueError("Control trace digest mismatch")
    args.output.mkdir(parents=True, exist_ok=True)
    controls = args.output / "reference"
    controls.mkdir(exist_ok=True)
    marks = json.loads((args.run / "markers.json").read_text())
    manifest = json.loads((args.motion_inputs / "motion.json").read_text())
    sources = []
    for path in manifest["frames"]:
        with Image.open(args.motion_inputs / path) as image:
            fitted = ImageOps.fit(image.convert("RGB"), (1280,480), method=Image.Resampling.LANCZOS)
            sources.append(np.asarray(fitted, dtype=np.uint8))
    if len(sources) != 26:
        raise ValueError("Expected the 26-frame recorded source")
    hud_checksums = []
    frames = []
    stage_frames = {}
    panel_draws = {}
    opts = dict(dis=False, every=10**9, min_height=100, linear_tex=False, nocull=False,
                flip=True, rot=False, gpu=False)
    regions = {"speed": (98,194,280,285), "tach": (398,0,790,190),
               "ready": (672,333,784,383), "refuel": (768,390,1068,468)}

    class Observer(Gpu):
        cluster_count = 0
        hud_count = 0
        clear_count = 0

        def geometry(self, words):
            geo = super().geometry(words)
            if (geo is None or self.with_map or "redraw-rpm-3500" not in marks
                    or self.S(0x2040) != (480 << 16 | 864)):
                return geo
            _, indices, temps = geo
            registers = temps.copy()
            program = self.S(0x85c)
            run_shader(Code(self.shader), program & 65535, program >> 16, registers, self.uni(0x5000))
            pos = registers[indices, self.S(0x810) & 63, :].astype(float)
            xy = (pos[:, :2] / pos[:, 3, None] * [self.F(0xa00), self.F(0xa04)]
                  + [self.F(0xa0c), self.F(0xa10)])
            bounds = np.concatenate((xy.min(axis=0), xy.max(axis=0))).round(3).tolist()
            panel_draws.setdefault(self.stage, []).append(bounds)
            return geo

        def ts_cleared(self):
            color, depth = super().ts_cleared()
            if color is None or (self.S(0x1434) & 0x3ffff) // 4 != 1280:
                return color, depth
            self.clear_count += 1
            if not self.with_map:
                return color, depth
            if color != 0:
                raise ValueError("Expected original transparent black cluster clear")
            # Supply only the host clear color surface. All stock draws follow.
            surface = self.surface(self.color_base(), 1280, 480)[:480]
            surface[:, :, :3] = sources[self.cluster_count % len(sources)][::-1] * np.float32(.34 / 255)
            surface[:, :, 3] = 1
            return None, depth

        def resolve(self):
            before = self.nframe
            super().resolve()
            if self.nframe == before:
                return
            height, width = self.last.shape[:2]
            rgb = pixels(self.last)
            if (width, height) == (480,240):
                checksum = hashlib.sha256(rgb.tobytes()).hexdigest()
                if self.with_map:
                    if checksum != hud_checksums[self.hud_count]:
                        raise ValueError(f"HUD changed at output {self.hud_count+1}")
                else:
                    hud_checksums.append(checksum)
                self.hud_count += 1
            elif (width, height) == (1280,480):
                self.cluster_count += 1
                if self.clear_count != 1:
                    raise ValueError(f"Unexpected cluster clear count at {self.cluster_count}")
                self.clear_count = 0
                name = f"cluster-{self.cluster_count:03d}.png"
                if not self.with_map:
                    Image.fromarray(rgb).save(controls / name)
                    return
                with Image.open(controls / name) as im:
                    reference = np.asarray(im.convert("RGB"))
                changed = np.any(rgb != reference, axis=2)
                row = {"output": self.cluster_count, "source_index": (self.cluster_count-1)%len(sources),
                       "changed_edge_pixels": [int(changed[:,x].sum()) for x in (0,1279)]}
                for key,(x,y,right,bottom) in regions.items():
                    area = reference[y:bottom,x:right]
                    anchors = area.max(axis=2) == 255
                    diff = changed[y:bottom,x:right]
                    row[key] = {"bright_pixels": int(anchors.sum()), "bright_changed": int((diff&anchors).sum()),
                                "all_changed": int(diff.sum())}
                frames.append(row)
                if self.cluster_count in self.save_frames:
                    Image.fromarray(rgb).save(args.output / name)

    with trace.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        for with_map in (False, True):
            gpu = Observer(opts)
            gpu.with_map = with_map
            gpu.save_frames = {1,2,3,4,*stage_frames.values()}
            offset = 0
            for label, end in marks.items():
                gpu.stage = label
                commands(gpu, data, offset, end)
                offset = end
                if not with_map:
                    for name,size in (("cluster",(1280,480)), ("hud",(480,240))):
                        with Image.open(args.run / "captures" / f"{label}-{name}.png") as saved:
                            if not np.array_equal(pixels(gpu.lastby[size]), np.asarray(saved.convert("RGB"))):
                                raise ValueError(f"Stock capture mismatch: {label} {name}")
                    stage_frames[label] = gpu.cluster_count
                elif stage_frames[label] != gpu.cluster_count:
                    raise ValueError("Display sequence changed")
            if with_map and gpu.hud_count != len(hud_checksums):
                raise ValueError("HUD output count changed")
    report = dict(trace_sha256=digest, source_count=len(sources), hud_outputs_verified=len(hud_checksums),
                  stage_frames=stage_frames, cluster_outputs=len(frames), frames=frames)
    if "redraw-speed-30" in stage_frames:
        report["warning_interior"] = warning_interior(args.output, stage_frames)
    if "redraw-rpm-3500" in stage_frames:
        report["tach_control"] = tach_transition(args.output, stage_frames)
        report["video_draws"] = {label: {"draws": len(bounds),
                "distinct_bounds": sorted(set(map(tuple, bounds)))} for label, bounds in panel_draws.items()}
    (args.output / "dynamic-underlay.json").write_text(json.dumps(report,indent=2)+"\n")
    print(f"{len(frames)} cluster outputs and {len(hud_checksums)} HUD outputs compared",flush=True)


if __name__ == "__main__":
    main()
