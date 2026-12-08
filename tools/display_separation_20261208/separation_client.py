#!/usr/bin/env python3
"""Bounded, loopback-only B006 display-separation experiment.

Consumes exact private profile and same-host factory-reference images. It does
not boot an emulator, modify firmware, contact a vehicle, execute the worker or
infer a display selector from protocol acknowledgments. Run receivers serially.
"""
import argparse
import copy
import csv
import hashlib
import io
import json
import socket
import struct
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

PROFILE_SHA = "f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791"
DISPLAYS = ("hud", "cluster")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def load_png(path):
    data = path.read_bytes()
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.load()
    return data, im

def full_matches(haystack, needle):
    """Find complete exact source images; partial/clipped copies never match."""
    a = np.asarray(haystack)
    b = np.asarray(needle)
    h, w = b.shape[:2]
    if h > a.shape[0] or w > a.shape[1]:
        return []
    # Choose a source color that is rare in this actual output. This avoids
    # materializing a huge sliding-window view and does not assume placement.
    colors, counts = np.unique(b.reshape(-1, 3), axis=0, return_counts=True)
    colored = [(int(count), color) for color, count in zip(colors, counts) if np.any(color)]
    require(colored, "A fully black source cannot establish visible content")
    _, color = min(colored, key=lambda row: row[0])
    mask = np.all(a == color, axis=2)
    anchor_y, anchor_x = np.argwhere(np.all(b == color, axis=2))[0]
    matches = []
    for y, x in np.argwhere(mask):
        top, left = int(y-anchor_y), int(x-anchor_x)
        if top < 0 or left < 0 or top+h > a.shape[0] or left+w > a.shape[1]:
            continue
        if np.array_equal(a[top:top+h, left:left+w], b):
            matches.append([left, top, left+w, top+h])
    return matches

def differences(actual, baseline):
    if actual.size != baseline.size:
        return {"size_mismatch": [list(actual.size), list(baseline.size)], "pixels": None, "bbox": None}
    mask = np.any(np.asarray(actual) != np.asarray(baseline), axis=2)
    ys, xs = np.where(mask)
    return {"pixels": int(mask.sum()),
            "bbox": [int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)] if len(xs) else None}

def outside_differences(actual, baseline, matches, keys):
    if actual.size != baseline.size:
        return None
    mask = np.any(np.asarray(actual) != np.asarray(baseline), axis=2)
    for key in keys:
        for left, top, right, bottom in matches[key]:
            mask[top:bottom, left:right] = False
    return int(mask.sum())

def classify(matches, diffs, outside, keys):
    present = {d: all(matches[d][key] for key in keys) for d in DISPLAYS}
    unchanged = {d: diffs[d]["pixels"] == 0 for d in DISPLAYS}
    if present["hud"] and unchanged["cluster"] and outside["hud"] == 0:
        return "hud_only"
    if present["cluster"] and unchanged["hud"] and outside["cluster"] == 0:
        return "cluster_only"
    if present["hud"] and present["cluster"]:
        return "both"
    if unchanged["hud"] and unchanged["cluster"]:
        return "neither"
    return "partial_or_other"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True, type=Path)
    p.add_argument("--hmiemu-root", required=True, type=Path)
    p.add_argument("--runtime", required=True, type=Path)
    p.add_argument("--profile", required=True, type=Path)
    p.add_argument("--frames", required=True, type=Path)
    p.add_argument("--plan", required=True, type=Path)
    p.add_argument("--reference", required=True, type=Path,
                   help="Verified same-host factory hud.png and cluster.png")
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--frame-timeout", type=float, default=8)
    p.add_argument("--stable-seconds", type=float, default=.8)
    p.add_argument("--cases", nargs="+")
    args = p.parse_args()
    require(2 <= args.frame_timeout <= 30, "Bounded frame timeout required")
    require(.4 <= args.stable_seconds <= 3, "Bounded stability interval required")
    args.output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.hmiemu_root.resolve()))
    sys.path.insert(0, str(args.repo.resolve() / "tools"))
    from hmiemu.ports.someip_gate import ric_string
    from ric_resource import encode_bitmap_body
    from ric_rle32 import decode_bgra, swap_red_blue
    from ric_road_list import decode as decode_road, encode as encode_road

    profile = args.profile.read_bytes()
    require(digest(profile) == PROFILE_SHA, "Unrecognized private profile")
    require(profile[:8] == b"SHP1\0\12\0\7", "Unexpected profile header")
    commands, offset = [], 8
    for _ in range(17):
        method, length = struct.unpack_from(">HI", profile, offset)
        offset += 6
        commands.append((method, profile[offset:offset+length]))
        offset += length
    require(offset == len(profile), "Truncated private profile")
    require(commands[4][0] == 14, "Unexpected RoadInfo method")
    template = decode_road(commands[4][1])
    require(encode_road(template) == commands[4][1], "RoadInfo round-trip differs")
    require(template["handle"] == 200 and len(template["entries"]) == 1 and
            template["entries"][0]["resources"] == [0x01000009],
            "Unexpected one-image control template")
    require(template["entries"][0]["trailing_bytes"] == [0, 0],
            "Unobserved opaque trailing fields")

    plan = json.loads(args.plan.read_text())
    require(plan["schema"] == 1 and len(plan["cases"]) <= 40, "Unexpected plan")
    names = [c["name"] for c in plan["cases"]]
    require(len(set(names)) == len(names), "Duplicate case names")
    if args.cases:
        require(set(args.cases) <= set(names), "Unknown requested case")
    selected = [c for c in plan["cases"] if not args.cases or c["name"] in args.cases]
    require(selected, "Empty case list")
    rows = {r["key"]: r for r in csv.DictReader((args.frames/"frames.csv").open())}
    sources = {}
    for case in selected:
        require(case["goal"] in ("both", "hud_only", "cluster_only", "observe"), "Unknown goal")
        require(case["grouping"] in ("single", "one_entry", "two_entries"), "Unknown grouping")
        require(1 <= len(case["phases"]) <= 4, "Unbounded phase count")
        require(set(case) <= {"name", "goal", "required_control", "grouping", "phases", "basis", "road_type", "alignment"}, "Unknown case field")
        # Only codec-admitted enum values are accepted; changing one still needs
        # an explicit source basis in the experiment plan and is not a selector.
        for field in ("road_type", "alignment"):
            if field in case:
                require(case[field] in (0, 1) and bool(case["basis"]), "Untraced enum")
        for phase in case["phases"]:
            require(len(phase) == (1 if case["grouping"] == "single" else 2),
                    "Phase geometry does not match grouping")
            require(len(set(phase)) == len(phase), "Repeated image in a phase")
            for key in phase:
                if key in sources:
                    continue
                row = rows[key]
                width, height = int(row["width"]), int(row["height"])
                require(width in (150, 230, 231) and height == 36, "Unexpected source dimensions")
                raw = (args.frames/(key+".bgra")).read_bytes()
                rle = (args.frames/(key+".rle")).read_bytes()
                require(len(raw) == width*height*4, "Wrong raw source size")
                require(all(raw[n] == 255 for n in range(3, len(raw), 4)), "Nonopaque source")
                require(decode_bgra(rle, width*height) == swap_red_blue(raw), "Independent RLE decode differs")
                im = Image.frombytes("RGBA", (width, height), raw, "raw", "BGRA").convert("RGB")
                sources[key] = {"raw": raw, "rle": rle, "image": im, "width": width, "height": height, "row": row}
    require(len({digest(v["raw"]) for v in sources.values()}) == len(sources),
            "Source frames are not distinct")
    baselines, baseline_files = {}, {}
    for display in DISPLAYS:
        data, image = load_png(args.reference/(display+".png"))
        require(image.size == ((480, 240) if display == "hud" else (1280, 480)),
                "Unexpected baseline dimensions")
        baselines[display] = image
        baseline_files[display] = digest(data)
        (args.output/("baseline-"+display+".png")).write_bytes(data)

    ports_bytes = (args.runtime/"run/ports.json").read_bytes()
    ports = json.loads(ports_bytes)
    port = int(ports["someip"]["tcp"]["30502"])
    require(1024 <= port <= 65535, "Unexpected loopback port")
    sock = socket.create_connection(("127.0.0.1", port), timeout=8)
    sock.settimeout(8)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    sequence, transactions, outcomes = 0, [], []
    attempted, graph = set(), False
    cleanup_errors, failure = [], None
    final_restored = {d: False for d in DISPLAYS}
    context = {"case": "initialization", "phase": None}

    def exact(n):
        data = bytearray()
        while len(data) < n:
            part = sock.recv(n-len(data))
            if not part:
                raise EOFError("Emulator closed connection")
            data.extend(part)
        return bytes(data)

    def call(method, body):
        nonlocal sequence
        sequence += 1
        require(sequence <= 65535, "Sequence bound")
        packet = struct.pack(">HHIHHBBBB", 0xb006, method, 8+len(body), 0x5348, sequence, 1, 1, 0, 0)+body
        (args.output/f"request-{sequence:04d}.bin").write_bytes(packet)
        sock.sendall(packet)
        for _ in range(64):
            header = exact(16)
            service, rm, size, client, rs, proto, version, kind, rc = struct.unpack(">HHIHHBBBB", header)
            require(8 <= size <= 65544, "Oversized response")
            body_reply = exact(size-8)
            if service == 0xffff:
                continue
            require((service, rm, client, rs, proto, version, kind, rc) ==
                    (0xb006, method, 0x5348, sequence, 1, 1, 128, 0), "Mismatched/error response")
            (args.output/f"response-{sequence:04d}.bin").write_bytes(header+body_reply)
            transactions.append(dict(context, sequence=sequence, method=method,
                                     body_sha256=digest(body), response=body_reply.hex()))
            return body_reply
        raise RuntimeError("Cookie bound exceeded")

    def check(resource):
        return call(2, struct.pack(">II", 200, resource)+b"\1")

    def images():
        return {d: load_png(args.runtime/f"out/{d}.png")[1] for d in DISPLAYS}

    def stable_baseline(label, timeout=20):
        start, stable_start, last = time.monotonic(), None, None
        observations = 0
        while time.monotonic()-start < timeout:
            try:
                last = images()
                same = all(last[d].size == baselines[d].size and
                           last[d].tobytes() == baselines[d].tobytes() for d in DISPLAYS)
                if same:
                    observations += 1
                    stable_start = stable_start if stable_start is not None else time.monotonic()
                    if observations >= 3 and time.monotonic()-stable_start >= args.stable_seconds:
                        for d in DISPLAYS:
                            last[d].save(args.output/f"{label}-{d}.png")
                        return {"pass": True, "observations": observations, "seconds": time.monotonic()-start,
                                "differences": {d: differences(last[d], baselines[d]) for d in DISPLAYS}}
                else:
                    stable_start, observations = None, 0
            except (OSError, ValueError):
                stable_start, observations = None, 0
            time.sleep(.1)
        for d in DISPLAYS:
            if last:
                last[d].save(args.output/f"{label}-{d}.png")
        return {"pass": False, "observations": observations, "seconds": time.monotonic()-start,
                "differences": {d: differences(last[d], baselines[d]) for d in DISPLAYS} if last else {}}

    def cleanup(label):
        nonlocal graph
        errors = []
        if graph:
            for method, body in commands[10:]:
                try:
                    require(call(method, body) == b"", "Withdrawal rejected")
                except Exception as exc:
                    errors.append(repr(exc))
                    break
            graph = False if not errors else graph
        if not errors:
            for resource in sorted(attempted):
                try:
                    if check(resource) != b"\0":
                        require(call(8, struct.pack(">II", 200, resource)) == b"", "Removal rejected")
                    require(check(resource) == b"\0", "Resource remains present")
                except Exception as exc:
                    errors.append(repr(exc))
            if not errors:
                attempted.clear()
        restored = stable_baseline(label)
        return {"errors": errors, "factory_baseline": restored, "resources_absent": not attempted}

    def capture_phase(case, phase_index, keys):
        start, stable_start, stable_count = time.monotonic(), None, 0
        last, matches, diffs, outside, observed = None, {}, {}, {}, "no_capture"
        goal_met = False
        while time.monotonic()-start < args.frame_timeout:
            try:
                last = images()
                matches = {d: {key: full_matches(last[d], sources[key]["image"]) for key in keys} for d in DISPLAYS}
                diffs = {d: differences(last[d], baselines[d]) for d in DISPLAYS}
                outside = {d: outside_differences(last[d], baselines[d], matches[d], keys) for d in DISPLAYS}
                observed = classify(matches, diffs, outside, keys)
                goal_met = observed == case["goal"]
                # An observation case still waits for some complete correlated
                # source content; no acknowledgment or stale empty image passes.
                ready = goal_met if case["goal"] != "observe" else any(matches[d][key] for d in DISPLAYS for key in keys)
                if ready:
                    stable_count += 1
                    stable_start = stable_start if stable_start is not None else time.monotonic()
                    if stable_count >= 3 and time.monotonic()-stable_start >= args.stable_seconds:
                        break
                else:
                    stable_start, stable_count = None, 0
            except (OSError, ValueError):
                stable_start, stable_count = None, 0
            time.sleep(.1)
        require(last is not None, "No readable display capture")
        capture_files = {}
        for d in DISPLAYS:
            name = f"{case['name']}-phase-{phase_index:02d}-{d}.png"
            path = args.output/name
            last[d].save(path)
            capture_files[d] = {"file": name, "png_sha256": digest(path.read_bytes()),
                                "rgb_sha256": digest(last[d].tobytes()), "size": list(last[d].size)}
        stable = stable_count >= 3 and stable_start is not None and time.monotonic()-stable_start >= args.stable_seconds
        return {"phase": phase_index, "sources": keys, "classification": observed,
                "goal": case["goal"], "goal_met": (goal_met and stable) if case["goal"] != "observe" else None,
                "stable_observations": stable_count, "observed_seconds": time.monotonic()-start,
                "complete_source_matches": matches, "differences_from_factory": diffs,
                "pixels_changed_outside_complete_sources": outside, "captures": capture_files}

    try:
        reply = call(1, ric_string("BMW.IC.Guidance")+ric_string("ICGuidanceControl")+ric_string("")+struct.pack(">III", 3, 3, 1))
        require(reply[:4] == struct.pack(">I", 200), "Unexpected Guidance handle")
        require(call(4, struct.pack(">I", 200)) == b"", "Initial synchronize failed")
        initial = stable_baseline("initial-ready")
        require(initial["pass"], "Actual output does not match verified same-host baseline")
        for resource in (0x01000008, 0x01000009):
            require(check(resource) == b"\0", "An intended bitmap slot is occupied")
        for case in selected:
            case_out = {"name": case["name"], "definition": case, "phases": [], "cleanups": []}
            outcomes.append(case_out)
            previous = None
            for phase_index, keys in enumerate(case["phases"]):
                context.update(case=case["name"], phase=phase_index)
                # Two-resource cases need a complete clean boundary before a
                # second distinct pair because only owned slots8/9 are used.
                if previous is not None and len(keys) == 2:
                    clean = cleanup(f"{case['name']}-interphase-{phase_index:02d}")
                    case_out["cleanups"].append(clean)
                    require(not clean["errors"] and clean["factory_baseline"]["pass"] and clean["resources_absent"],
                            "Uncertain interphase cleanup")
                    previous = None
                ids = [0x01000009 if previous is None or previous[0] == 0x01000008 else 0x01000008] if len(keys) == 1 else [0x01000008, 0x01000009]
                for key, resource in zip(keys, ids):
                    require(check(resource) == b"\0", "Next bitmap slot is occupied")
                    source = sources[key]
                    attempted.add(resource)
                    require(call(3, encode_bitmap_body(200, resource, 1, (source["width"], source["height"]), source["rle"])) == b"", "Bitmap upload rejected")
                    require(check(resource) == b"\1", "Uploaded bitmap absent")
                road = copy.deepcopy(template)
                if case["grouping"] == "two_entries":
                    road["entries"] = [dict(resources=[resource], trailing_bytes=list(template["entries"][0]["trailing_bytes"])) for resource in ids]
                else:
                    road["entries"][0]["resources"] = ids
                for field in ("road_type", "alignment"):
                    if field in case:
                        road[field] = case[field]
                encoded_road = encode_road(road)
                graph = True
                for command_index, (method, body) in enumerate(commands[:10]):
                    if previous is not None and command_index != 4:
                        continue
                    require(call(method, encoded_road if command_index == 4 else body) == b"", "Graph selection rejected")
                if previous is not None:
                    for resource in previous:
                        require(call(8, struct.pack(">II", 200, resource)) == b"", "Retired bitmap removal rejected")
                        require(check(resource) == b"\0", "Retired bitmap still present")
                        attempted.discard(resource)
                previous = ids
                phase_out = capture_phase(case, phase_index, keys)
                phase_out["road_info"] = road
                phase_out["road_body_sha256"] = digest(encoded_road)
                case_out["phases"].append(phase_out)
                if case["required_control"]:
                    require(phase_out["goal_met"], "Required positive control failed")
            context.update(case=case["name"], phase="cleanup")
            clean = cleanup(case["name"]+"-cleared")
            case_out["cleanups"].append(clean)
            require(not clean["errors"] and clean["factory_baseline"]["pass"] and clean["resources_absent"],
                    "Uncertain case cleanup")
            case_out["goal_met"] = all(x["goal_met"] for x in case_out["phases"]) if case["goal"] != "observe" else None
    except BaseException as exc:
        failure = repr(exc)
    finally:
        context.update(case="final-cleanup", phase=None)
        final_cleanup = cleanup("final-cleared")
        cleanup_errors.extend(final_cleanup["errors"])
        final_restored = {d: final_cleanup["factory_baseline"]["differences"].get(d, {}).get("pixels") == 0 for d in DISPLAYS}
        sock.close()
        operational = failure is None and not cleanup_errors and final_cleanup["factory_baseline"]["pass"] and final_cleanup["resources_absent"]
        source_identity = {key: {"raw_sha256": digest(s["raw"]), "rle_sha256": digest(s["rle"]),
                                 "rgb_sha256": digest(s["image"].tobytes()), "row": s["row"]} for key, s in sources.items()}
        report = {"execution_pass": operational, "failure": failure, "cases": outcomes,
                  "hud_only_demonstrated": operational and any(c.get("goal_met") is True and c["definition"]["goal"] == "hud_only" for c in outcomes),
                  "cluster_only_demonstrated": operational and any(c.get("goal_met") is True and c["definition"]["goal"] == "cluster_only" for c in outcomes),
                  "whole_display_restored": final_restored, "cleanup_errors": cleanup_errors,
                  "final_cleanup": final_cleanup, "transactions": transactions,
                  "source_frames": source_identity, "profile_sha256": digest(profile),
                  "plan_sha256": digest(args.plan.read_bytes()), "plan_scope": plan["scope"],
                  "client_source_sha256": digest(Path(__file__).read_bytes()),
                  "source_generation_receipt_sha256": digest((args.frames.parent/"generation-receipt.json").read_bytes()),
                  "codec_sources_sha256": {str(path.relative_to(args.repo)): digest(path.read_bytes()) for path in
                                          (args.repo/"tools/ric_road_list.py", args.repo/"tools/ric_resource.py",
                                           args.repo/"tools/ric_rle32.py")},
                  "executed_arguments": sys.argv,
                  "factory_reference_png_sha256": baseline_files,
                  "runtime_ports_sha256": digest(ports_bytes),
                  "scope": "Synthetic source-rendered frames through normal loopback Guidance ingress. Complete source matches and full non-target factory-baseline equality required for a selective result. No physical vehicle, DME, native worker/menu, physical latency, or persistence claim. Firmware identities and orchestration belong to the enclosing run receipt."}
        (args.output/"result.json").write_text(json.dumps(report, indent=2)+"\n")
        print(json.dumps({"execution_pass": operational, "hud_only_demonstrated": report["hud_only_demonstrated"],
                          "cluster_only_demonstrated": report["cluster_only_demonstrated"], "failure": failure,
                          "case_count": len(outcomes), "transactions": len(transactions),
                          "whole_display_restored": final_restored, "cleanup_errors": cleanup_errors}))
    return 0 if operational else 1

if __name__ == "__main__":
    raise SystemExit(main())
