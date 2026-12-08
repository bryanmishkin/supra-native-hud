#!/usr/bin/env python3
"""Run candidate metric tests with an independently built original-frame oracle.

Requires git and g++; no emulator, network, firmware or vehicle access. The
pinned pre-change commit must already exist in the local object database.
"""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import time
from pathlib import Path

BASELINE = "927fa95712bfc676b5a99dfa9be84e7d6fe655ba"
LEGACY_SHA = "13708c10131702968679b6e27737f3e05b79ee54b266d1d01dda898586ebced3"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--compiler", default="g++")
    parser.add_argument("--disable-leak-check", action="store_true",
                        help="For executor ptrace restrictions; ASan/UBSan stay enabled")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    environment = dict(os.environ)
    environment["ASAN_OPTIONS"] = ("detect_leaks=0:" if args.disable_leak_check else "") + "halt_on_error=1"
    environment["UBSAN_OPTIONS"] = "halt_on_error=1:print_stacktrace=1"
    report = {"baseline_commit": BASELINE, "host": platform.platform(),
              "leak_check_disabled": args.disable_leak_check, "runs": [],
              "source_sha256": {}, "binary_sha256": {},
              "scope": "Host C++98 behavior and synthetic pixels. No native menu, firmware, scheduler, target ABI or vehicle-availability claim."}

    def run(label, command):
        start = time.monotonic()
        result = subprocess.run(command, cwd=root, env=environment, capture_output=True, text=True)
        (output / (label + ".stdout")).write_text(result.stdout)
        (output / (label + ".stderr")).write_text(result.stderr)
        record = {"label": label, "command": command, "exit": result.returncode,
                  "seconds": time.monotonic() - start}
        report["runs"].append(record)
        print(json.dumps(record), flush=True)
        if result.returncode:
            raise RuntimeError(label + " failed; output retained")

    def build(label, sources, include, sanitize=True):
        command = [args.compiler, "-std=c++98", "-O1", "-g", "-Wall", "-Wextra",
                   "-Werror", "-Wno-misleading-indentation", "-DSUPRA_V22", "-I" + str(include)]
        if sanitize:
            command += ["-fsanitize=address,undefined", "-fno-omit-frame-pointer"]
        binary = output / label
        command += [str(p) for p in sources] + ["-o", str(binary)]
        run(label + "-build", command)
        report["binary_sha256"][label] = hashlib.sha256(binary.read_bytes()).hexdigest()
        for path in sources:
            report["source_sha256"][str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        return str(binary)

    try:
        baseline = output / "baseline"
        paths = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", BASELINE, "src/"], cwd=root, text=True).splitlines()
        if not paths:
            raise RuntimeError("Pinned baseline is unavailable")
        for path in paths:
            destination = baseline / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(subprocess.check_output(["git", "show", BASELINE + ":" + path], cwd=root))
        oracle = build("original-frames", [
            root / "tools/metric_inventory/render_legacy_frames.cpp",
            baseline / "src/tach_bitmap.cpp", baseline / "src/hud_core.cpp"],
            baseline / "src", sanitize=False)
        reference = output / "legacy-frames.bgra"
        run("original-frame-capture", [oracle, str(reference)])
        report["legacy_sha256"] = hashlib.sha256(reference.read_bytes()).hexdigest()
        if report["legacy_sha256"] != LEGACY_SHA:
            raise RuntimeError("Original-frame oracle differs from pre-change capture")
        common = [root / "src/tach_bitmap.cpp", root / "src/hud_core.cpp"]
        catalog = build("catalog", [root / "tests/test_metric_catalog.cpp"], root / "src")
        run("catalog", [catalog])
        renderer = build("renderer", [root / "tests/test_metric_slot_rendering.cpp"] + common, root / "src")
        candidates = output / "candidate-frames"
        candidates.mkdir()
        run("renderer", [renderer, "--verify-baseline", str(reference), str(candidates)])
        layout = build("existing-layout", [root / "tests/test_v23_layouts.cpp"] + common, root / "src")
        run("existing-layout", [layout])
        callbacks = build("existing-callbacks", [root / "tests/test_v23_native_settings.cpp"], root / "src")
        run("existing-callbacks", [callbacks])
        for name in ["metric_display.hpp", "metric_catalog.hpp", "metric_selection_preference.hpp",
                     "tach_bitmap.hpp", "v23_bitmap.inc"]:
            path = root / "src" / name
            report["source_sha256"][str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        report["pass"] = True
    except Exception as exc:
        report["pass"] = False
        report["failure"] = repr(exc)
    finally:
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
