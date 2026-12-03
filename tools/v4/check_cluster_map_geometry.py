"""Compare the stock video panel with a full-screen geometry control at the same draw."""
import argparse
import copy
import hashlib
import json
import mmap
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image

from replay_cluster_background import commands


def scene_panels(decoded, parser_dir):
    """Locate billboard records using the existing checked 008 package reader."""
    sys.path.insert(0, str(parser_dir))
    from audit_composition import parse
    nor = (decoded / "5ffc-dd400000-flash.bin").read_bytes()[0x80000:]
    nor += b"".join((decoded / f"5ffc-dd{i}00000-flash.bin").read_bytes() for i in "56789")
    packages = [(nor, "db767b82a528e85c16a290ecd6ee2bf77a8ac2823d2a0dce72807514c3adac6a"),
                ((decoded / "5ffe-d9820000-flash.bin").read_bytes(),
                 "4a8ba6338e9f316cb8fdd7e8d083f0e6775f47193b205c9abd8a8d06269a34f0")]
    panels = []
    for package, expected in packages:
        names, records, stats = parse(package)
        if stats["sha256"] != expected:
            raise ValueError("Unexpected graphics package")
        for (kind, scene), raw in records.items():
            if kind not in (0x941, 0x981):
                continue
            for offset in range(0, len(raw) - 0x118, 4):
                length, typ, key = struct.unpack_from("<III", raw, offset)
                if typ != 0x944 or key not in names or not 0x118 <= length <= len(raw) - offset:
                    continue
                program = struct.unpack_from("<I", raw, offset + 0x114)[0]
                if names.get(program) != "Imports#ki#ki_Navi#ki_NaviPiP#fx_pipShaderProgram":
                    continue
                panels.append(dict(scene=scene, name=names[key], record_offset=hex(offset),
                                   local_xyz=struct.unpack_from("<3f", raw, offset+0x4c),
                                   size=struct.unpack_from("<2f", raw, offset+0xc0)))
    return panels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("renderer", "run", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--scene-inputs", nargs=2, metavar=("DECODED_008", "PACKAGE_READER"), type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.renderer))
    from vivrender import Code, Gpu, run_shader

    trace = args.run / "gt.gpu3d"
    with trace.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != "833994e6e88ea29275cefd5cc91785e346ab7fc045a069bae1013a262caf304b":
        raise ValueError("Requires the original boot-02 trace")
    args.out.mkdir(parents=True, exist_ok=True)
    marks = json.loads((args.run / "markers.json").read_text())
    regions = {"speed": (125,194,280,285), "tach": (398,0,790,190),
               "ready": (672,333,784,383), "refuel": (768,390,1068,468)}
    with Image.open(args.run / "captures/motion-0000-cluster.png") as saved:
        stock = np.asarray(saved.convert("RGB"))
    anchors = {name: stock[y:b, x:r].max(axis=2) == 255 for name,(x,y,r,b) in regions.items()}

    class Probe(Gpu):
        mode = None

        def draw(self, words):
            if self.mode != "original" or self.color_base() != 0x13fb0000:
                return super().draw(words)
            surface = self.surf[self.color_base()][:480, :, :3][::-1]
            before = {name: surface[y:b, x:r][anchors[name]] for name,(x,y,r,b) in regions.items()}
            super().draw(words)
            surface = self.surf[self.color_base()][:480, :, :3][::-1]
            changes = {}
            for name,(x,y,r,b) in regions.items():
                after = surface[y:b, x:r][anchors[name]]
                count = int((after != before[name]).any(axis=1).sum())
                if count:
                    changes[name] = count
            if changes:
                self.foreground.append({"draw": self.ndraw, "changed_reference_pixels": changes})

        def project(self, temps, indices):
            registers = temps.copy()
            program = self.S(0x85c)
            run_shader(Code(self.shader), program & 65535, program >> 16, registers, self.uni(0x5000))
            pos = registers[indices, self.S(0x810) & 63, :].astype(float)
            return (pos[:, :2] / pos[:, 3, None] * [self.F(0xa00), self.F(0xa04)]
                    + [self.F(0xa0c), self.F(0xa10)])

        def geometry(self, words):
            geo = super().geometry(words)
            if geo is None or self.mode is None or self.S(0x2040) != (480 << 16 | 864):
                return geo
            primitive, idx, temps = geo
            if self.color_base() != 0x13fb0000 or self.S(0x2400) != 0x2db3000:
                raise ValueError("Unexpected video source or destination")
            xy = temps[idx, 0, :2].copy()
            if xy.tolist() != [[-207,-110],[207,-110],[-207,110],[207,110]]:
                raise ValueError("Unexpected local rectangle")
            pixels = self.project(temps, idx)
            self.draw_info.append({"draw":self.ndraw, "local":xy.tolist(), "screen":pixels.tolist()})
            if self.mode.startswith("wide"):
                # Solve each axis for the original projection, then change only
                # vertex register 0. The UVs and all subsequent draws are original.
                slope = (pixels[3] - pixels[0]) / (xy[3] - xy[0])
                corners = np.array([[0,0],[1280,0],[0,480],[1280,480]])
                temps[idx, 0, :2] = xy[0] + (corners - pixels[0]) / slope
                if not np.allclose(self.project(temps, idx), corners, atol=0.001):
                    raise ValueError("Wide rectangle did not project to the display edges")
            if self.mode in ("transparent", "wide-marker"):
                fill = bytes([255, 0, 255, 255]) if self.mode == "wide-marker" else bytes(4)
                self.mem[self.S(0x2400)] = fill * (864 * 480)
            return primitive, idx, temps

    options = dict(dis=False,every=10**9,min_height=100,linear_tex=False,nocull=False,
                   flip=True,rot=False,gpu=False)
    images = {}
    with trace.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        seed = Probe(options)
        seed.skip = True
        commands(seed, data, 0, 8194712)
        seed.skip = False
        commands(seed, data, 8194712, marks["motion-first"])
        for mode in ("original", "transparent", "wide-original", "wide-marker"):
            gpu = copy.deepcopy(seed)
            gpu.mode = mode
            gpu.draw_info = []
            gpu.foreground = []
            commands(gpu, data, marks["motion-first"], marks["motion-0000"])
            if len(gpu.draw_info) != 1:
                raise ValueError("Expected exactly one video draw")
            if mode == "original":
                foreground = gpu.foreground
            for label, size in [("cluster",(1280,480)), ("hud",(480,240))]:
                frame = np.uint8(np.clip(gpu.lastby[size][::-1,:,:3],0,1)*255+0.5)
                if mode == "original" or label == "hud":
                    expected = Image.open(args.run/"captures"/f"motion-0000-{label}.png").convert("RGB")
                    if not np.array_equal(frame, np.asarray(expected)):
                        raise ValueError(f"Unexpected {mode} {label} output")
                if label == "cluster":
                    images[mode] = frame
                    Image.fromarray(frame).save(args.out / f"{mode}.png")
    reference = images["transparent"]
    report = {"trace_sha256":digest, "original_geometry":gpu.draw_info[0], "original_foreground_draws":foreground, "diagnostics":{}}
    for mode in ("wide-original", "wide-marker"):
        delta = (images[mode] != reference).any(axis=2)
        result = {"changed_pixels":int(delta.sum()),"edge_column_changes":[int(delta[:,i].sum()) for i in (0,-1)]}
        for label,(x,y,r,b) in regions.items():
            anchors = reference[y:b,x:r].max(axis=2)==255
            result[label] = {"factory_reference_pixels":int(anchors.sum()),
                             "changed":int((delta[y:b,x:r] & anchors).sum())}
        report["diagnostics"][mode] = result
    if args.scene_inputs:
        report["serialized_video_panels"] = scene_panels(*args.scene_inputs)
    (args.out/"geometry.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report["diagnostics"],indent=2))


if __name__ == "__main__":
    main()
