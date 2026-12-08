#!/usr/bin/env python3
"""Compare generated surfaces using HMIEmu's Linux EGL and NumPy backends.

Use the pinned HMIEmu checkout with the destination-clear patch followed by
linux-egl-context.patch. No proprietary firmware or receiver run is needed.
"""
import argparse
import ctypes as C
import hashlib
import json
import os
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--hmiemu-root", type=Path, required=True,
        help="HMIEmu checkout with both documented host patches applied",
    )
    parser.add_argument(
        "--output", type=Path, required=True,
        help="New JSON result file; an existing file is not overwritten",
    )
    args = parser.parse_args()
    if not sys.platform.startswith("linux"):
        parser.error("The EGL context adapter is an opt-in Linux backend")
    renderer_dir = args.hmiemu_root.resolve() / "hmiemu" / "run"
    for name in ("vivrender.py", "vivgl.py", "egl_context.py"):
        if not (renderer_dir / name).is_file():
            parser.error("Missing renderer module: " + name)
    if args.output.exists():
        parser.error("The output file already exists; choose a new filename")
    args.output.parent.mkdir(parents=True, exist_ok=True)

    # Preserve the recorded test's explicit context and Mesa software choice.
    os.environ["HMIEMU_HOST_EGL"] = "1"
    os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"
    sys.path.insert(0, str(renderer_dir))
    import numpy as np
    from vivrender import Gpu
    from vivgl import GlGpu

    options = dict(
        min_height=0, every=10**9, flip=False,
        out=str(args.output.parent.resolve()),
    )
    rows = []

    def pixels(values):
        return (np.clip(values, 0, 1) * 255 + 0.5).astype(np.uint8)

    def check(name, cpu, gpu, address, width, height):
        expected = pixels(cpu.surf[address][:height, :width])
        actual = pixels(gpu.readback(address, width, height))
        exact = bool(np.array_equal(expected, actual))
        rows.append(dict(
            case=name,
            exact=exact,
            pixels=width * height,
            expected_sha256=hashlib.sha256(expected.tobytes()).hexdigest(),
            actual_sha256=hashlib.sha256(actual.tobytes()).hexdigest(),
        ))
        if not exact:
            raise RuntimeError("Surface mismatch: " + name)

    for multi in (False, True):
        for color in (0, 0xFFFFFFFF, 0xFF1234E7, 0x8FB76219):
            cpu, gpu = Gpu(options), GlGpu(options)
            cpu.surface(0x2000, 16, 64)[...] = 1
            gpu.clear(gpu.target(0x2000, 16, 64), 0xFFFFFFFF)
            states = {
                0x1610: 0x2000,
                0x1614: int(multi) << 30,
                0x160C: 64,
                0x1620: (4 << 16) | 5,
                0x163C: 0x1000F,
                0x1640: color,
                0x1700: (2 << 16) | 1,
                0x1704: (10 << 16) | 3,
            }
            for address, value in states.items():
                cpu.st[address >> 2] = value
                gpu.st[address >> 2] = value
            # The existing clear path must reset a previous partial color mask.
            gpu.gl.glColorMask(1, 0, 1, 0)
            cpu.resolve()
            gpu.resolve()
            check(f"clear-{multi}-{color:08x}", cpu, gpu, 0x2000, 16, 64)

    for internal in (False, True):
        cpu, gpu = Gpu(options), GlGpu(options)
        width, height = 16, 64
        y, x = np.mgrid[:height, :width]
        raw = np.stack(
            (x * 17, y * 4, (x + y) % 2 * 255, np.full_like(x, 255)),
            axis=2,
        ).astype(np.uint8)
        cpu.surface(0x1000, width, height)[...] = raw.astype(np.float32) / 255
        source = gpu.target(0x1000, width, height)
        gl = gpu.gl
        gl.glBindTexture(0x0DE1, source["tex"])
        gl.glTexSubImage2D.argtypes = [
            C.c_uint, C.c_int, C.c_int, C.c_int, C.c_int, C.c_int,
            C.c_uint, C.c_uint, C.c_void_p,
        ]
        gl.glTexSubImage2D(
            0x0DE1, 0, 0, 0, width, height, 0x1908, 0x1401, raw.ctypes.data,
        )
        states = {
            0x1604: int(internal) << 14,
            0x1608: 0x1000,
            0x1610: 0x2000,
            0x1614: width * 16,
            0x1620: (height << 16) | width,
        }
        for address, value in states.items():
            cpu.st[address >> 2] = value
            gpu.st[address >> 2] = value
        cpu.resolve()
        gpu.resolve()
        check(
            f"rgba-copy-internal-{internal}",
            cpu, gpu, 0x2000, width, height,
        )

    info = {
        "pass": all(row["exact"] for row in rows),
        "cases": rows,
        "renderer": gpu.gl.glGetString(0x1F01).decode(),
        "version": gpu.gl.glGetString(0x1F02).decode(),
        "scope": (
            "Generated surfaces compare actual host EGL/OpenGL to the existing "
            "software renderer: destination clears, two-pipe rectangles, opaque "
            "and translucent channel values, stale colour-mask reset, internal "
            "texture and display copies. This does not prove all shader "
            "operations or receiver behavior."
        ),
    }
    with args.output.open("x") as output:
        output.write(json.dumps(info, indent=2) + "\n")
    print(json.dumps({
        "pass": info["pass"], "cases": len(rows),
        "renderer": info["renderer"], "version": info["version"],
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
