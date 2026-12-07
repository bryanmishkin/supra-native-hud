#!/usr/bin/env python3
"""Translate exact native-finalized HMI shaders with the retained recompiler.

Outputs remain renderer candidates, especially fragment sampling/packing. This
does not relax the recompiler's opcode admission or replace failed shaders.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("rootfs", "emulator", "finalized", "recompiler", "spirv_cross", "output"):
        p.add_argument(arg, type=Path)
    args = p.parse_args()
    for key, value in vars(args).items():
        setattr(args, key, value.resolve())
    if args.output.exists():
        p.error("Refusing to overwrite translation evidence")
    args.output.relative_to(args.emulator)  # maps must resolve in private emulator source
    args.output.mkdir(parents=True)
    inputs = json.loads((args.finalized / "manifest.json").read_text())
    results, mappings = [], {"vertex": [], "fragment": []}
    for row in inputs["results"]:
        stage, name = row["stage"], row["name"]
        source = args.rootfs / "opt/hmi/ID5/data/ro" / row["asset_path"]
        if row["status"] != "passed" or sha(source) != row["source_sha256"]:
            raise ValueError(f"Unqualified native input: {name}")
        fixture = args.finalized / name
        if sha(fixture / (stage + ".final.bin")) != row["final_sha256"]:
            raise ValueError(f"Modified native finalized allocation: {name}")
        for file, details in row["ranges"].items():
            if sha(fixture / file) != details["sha256"]:
                raise ValueError(f"Modified native output: {name}/{file}")
        directory = args.output / name
        directory.mkdir()
        spv, cross, glsl = [directory / n for n in ("program.spv", "cross.glsl", "mapped.glsl")]
        commands = [
            [str(args.recompiler), str(fixture), stage, str(spv)] +
                (["--native-register-interface"] if stage == "vertex" else []),
            [str(args.spirv_cross), str(spv), "--version", "300", "--es", "--output", str(cross)],
        ]
        adapter = "make-hmi-essl-from-usse.py" if stage == "vertex" else "make-hmi-essl-from-fragment-usse.py"
        command = [sys.executable, str(args.emulator / "tools" / adapter), str(source), str(cross)]
        if stage == "fragment":
            command.append(str(fixture / "fragment.table_44.bin"))
        command += [str(fixture / (stage + ".table_54.bin")), str(glsl), "--metadata", str(directory / "metadata.json")]
        commands.append(command)
        result = dict(name=name, stage=stage, asset=row["asset_path"], commands=[])
        for command in commands:
            completed = subprocess.run(command, text=True, capture_output=True, timeout=30)
            result["commands"].append(dict(argv=command, returncode=completed.returncode,
                                            stdout=completed.stdout, stderr=completed.stderr))
            if completed.returncode:
                result["status"] = "failed"
                break
        else:
            result["status"] = "translated-candidate"
            mappings[stage].append(dict(asset_path=row["asset_path"], shader_sha256=sha(source),
                source_path=glsl.relative_to(args.emulator).as_posix(), source_essl_sha256=sha(glsl),
                basis="Exact Supra shader and native finalizer tables; retained guarded translator; fragment sampling remains a renderer candidate"))
        results.append(result)
    for stage in mappings:
        (args.output / (stage + "-map.json")).write_text(json.dumps(dict(
            schema="idrive6-hmi-exact-" + stage + "-map-v1", mappings=mappings[stage]), indent=2) + "\n")
    report = dict(recompiler_sha256=sha(args.recompiler), spirv_cross_sha256=sha(args.spirv_cross),
                  finalizer_manifest_sha256=sha(args.finalized / "manifest.json"), results=results,
                  native_menu_verified=False, scope="Translation only; no framebuffer or callback acceptance")
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"translated": sum(len(x) for x in mappings.values()),
                      "failed": [r["asset"] for r in results if r["status"] == "failed"]}))
    if any(r["status"] == "failed" for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
