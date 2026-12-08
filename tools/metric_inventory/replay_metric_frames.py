#!/usr/bin/env python3
"""Feed generated test frames to an already booted local stock receiver emulator.

This is explicitly a frame-sender test. It does not execute native menu input,
the worker's AF_UNIX handoff, a DME, or vehicle telemetry. The only network
destination is a loopback port published by the local emulator. No image or
firmware modification is performed. Run serially after factory startup settles.
"""
import argparse
import csv
import hashlib
import io
import json
import socket
import struct
import sys
import time
from pathlib import Path

from PIL import Image

PROFILE_SHA = "f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791"
RECTANGLE = (207, 55, 437, 91)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hmiemu-root", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--frames", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frame-timeout", type=float, default=8.0)
    args = parser.parse_args()
    require(0 < args.frame_timeout <= 30, "Frame timeout must be bounded")
    args.output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.hmiemu_root.resolve()))
    from hmiemu.ports.someip_gate import ric_string
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from ric_resource import encode_bitmap_body
    from ric_rle32 import decode_bgra, swap_red_blue

    profile = args.profile.read_bytes()
    require(digest(profile) == PROFILE_SHA, "Unexpected receiver profile")
    require(profile[:4] == b"SHP1", "Unexpected profile header")
    setup_n, cleanup_n = struct.unpack_from(">HH", profile, 4)
    require((setup_n, cleanup_n) == (10, 7), "Unexpected command counts")
    commands, offset = [], 8
    for _ in range(setup_n + cleanup_n):
        method, length = struct.unpack_from(">HI", profile, offset)
        offset += 6
        commands.append((method, profile[offset:offset + length]))
        offset += length
    require(offset == len(profile), "Truncated profile")
    frame_rows = list(csv.DictReader((args.frames / "frames.csv").open()))
    require(len(frame_rows) == 39, "Expected complete 39-frame matrix")
    require([int(row["index"]) for row in frame_rows] == list(range(39)), "Unexpected frame ordering")
    source_frames = []
    for row in frame_rows:
        stem = f"frame-{int(row['index']):03d}"
        raw = (args.frames / (stem + ".bgra")).read_bytes()
        encoded = (args.frames / (stem + ".rle")).read_bytes()
        require(len(raw) == 230 * 36 * 4, "Wrong source geometry")
        require(decode_bgra(encoded, 230 * 36) == swap_red_blue(raw), "Encoder disagreement")
        source_frames.append((row, raw, encoded))

    ports = json.loads((args.runtime / "run/ports.json").read_text())
    port = int(ports["someip"]["tcp"]["30502"])
    require(1024 <= port <= 65535, "Unexpected local emulator port")
    sock = socket.create_connection(("127.0.0.1", port), timeout=8)
    sock.settimeout(8)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    sequence, transactions, cases, attempted = 0, [], [], set()
    cleanup_errors, failure = [], None
    graph = False
    baselines = {}
    baseline_sizes = {}

    def exact(length):
        data = bytearray()
        while len(data) < length:
            part = sock.recv(length - len(data))
            if not part:
                raise EOFError("Emulator connection ended")
            data.extend(part)
        return bytes(data)

    def call(method, body):
        nonlocal sequence
        sequence += 1
        packet = struct.pack(">HHIHHBBBB", 0xb006, method, 8 + len(body), 0x5348, sequence, 1, 1, 0, 0) + body
        (args.output / f"request-{sequence:04d}.bin").write_bytes(packet)
        sock.sendall(packet)
        for _ in range(64):
            header = exact(16)
            svc, reply_method, length, client, session, proto, interface, kind, rc = struct.unpack(">HHIHHBBBB", header)
            require(8 <= length <= 65544, "Oversized reply")
            response = exact(length - 8)
            if svc == 0xffff:
                continue
            require((svc, reply_method, client, session, proto, interface, kind, rc) ==
                    (0xb006, method, 0x5348, sequence, 1, 1, 128, 0), "Mismatched reply")
            (args.output / f"response-{sequence:04d}.bin").write_bytes(header + response)
            transactions.append({"sequence": sequence, "method": method, "body_sha256": digest(body), "response": response.hex()})
            return response
        raise RuntimeError("Cookie bound exceeded")

    def read_image(display):
        # PNG publication may overlap a read; retry incomplete files without
        # accepting their bytes or changing the expected pixel comparison.
        data = (args.runtime / f"out/{display}.png").read_bytes()
        image = Image.open(io.BytesIO(data)).convert("RGB")
        image.load()
        return data, image

    def capture(display, name):
        deadline = time.monotonic() + args.frame_timeout
        while True:
            try:
                data, image = read_image(display)
                (args.output / f"{name}-{display}.png").write_bytes(data)
                return image
            except (OSError, ValueError):
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.1)

    def check(resource):
        return struct.pack(">II", 200, resource) + b"\1"

    try:
        reply = call(1, ric_string("BMW.IC.Guidance") + ric_string("ICGuidanceControl") + ric_string("") + struct.pack(">III", 3, 3, 1))
        require(reply[:4] == struct.pack(">I", 200), "Guidance registration failed")
        require(call(4, struct.pack(">I", 200)) == b"", "Guidance synchronization failed")
        time.sleep(3)
        for display in ("hud", "cluster"):
            initial_image = capture(display, "baseline")
            baselines[display] = initial_image.tobytes()
            baseline_sizes[display] = initial_image.size
        require(baseline_sizes["hud"][0] >= RECTANGLE[2] and
                baseline_sizes["hud"][1] >= RECTANGLE[3], "HUD image too small")
        for resource in (0x01000008, 0x01000009):
            require(call(2, check(resource)) == b"\0", "Resource already owned")
        previous = None
        for row, raw, encoded in source_frames:
            index = int(row["index"])
            resource = (0x01000009, 0x01000008)[index % 2]
            attempted.add(resource)
            require(call(3, encode_bitmap_body(200, resource, 1, (230, 36), encoded)) == b"", "Upload rejected")
            graph = True
            for command_index, (method, body) in enumerate(commands[:setup_n]):
                if previous is not None and command_index != 4:
                    continue
                if command_index == 4:
                    require(body[32:36] == struct.pack(">I", 0x01000009), "Unknown selector field")
                    body = body[:32] + struct.pack(">I", resource) + body[36:]
                require(call(method, body) == b"", "Selection rejected")
            if previous is not None:
                require(call(8, struct.pack(">II", 200, previous)) == b"", "Prior resource not released")
                require(call(2, check(previous)) == b"\0", "Prior resource still exists")
            previous = resource
            expected = Image.frombytes("RGBA", (230, 36), raw, "raw", "BGRA").convert("RGB").tobytes()
            start = time.monotonic()
            matched, last = False, None
            while time.monotonic() - start < args.frame_timeout:
                try:
                    _, last = read_image("hud")
                    matched = last.size == baseline_sizes["hud"] and last.crop(RECTANGLE).tobytes() == expected
                    if matched:
                        break
                except (OSError, ValueError):
                    pass
                time.sleep(0.1)
            if last is not None:
                last.save(args.output / f"frame-{index:03d}-hud.png")
                last.crop(RECTANGLE).save(args.output / f"frame-{index:03d}-crop.png")
            cases.append(dict(row, matched=matched, observed_seconds=time.monotonic() - start,
                              source_sha256=digest(raw), expected_rgb_sha256=digest(expected)))
            require(matched, f"Full-frame mismatch at source frame {index}")
    except BaseException as exc:
        failure = repr(exc)
    finally:
        if graph:
            for method, body in commands[setup_n:]:
                try:
                    require(call(method, body) == b"", "Withdrawal rejected")
                except Exception as exc:
                    cleanup_errors.append(repr(exc))
        if not cleanup_errors:
            for resource in sorted(attempted):
                try:
                    if call(2, check(resource)) != b"\0":
                        require(call(8, struct.pack(">II", 200, resource)) == b"", "Removal rejected")
                    require(call(2, check(resource)) == b"\0", "Resource retained")
                except Exception as exc:
                    cleanup_errors.append(repr(exc))
        restored = {}
        for display, baseline in baselines.items():
            start = time.monotonic()
            restored[display] = False
            while time.monotonic() - start < 20:
                try:
                    data, observed = read_image(display)
                    if observed.size == baseline_sizes[display] and observed.tobytes() == baseline:
                        (args.output / f"cleared-{display}.png").write_bytes(data)
                        restored[display] = True
                        break
                except (OSError, ValueError):
                    pass
                time.sleep(0.2)
        sock.close()
        success = failure is None and len(cases) == 39 and all(c["matched"] for c in cases) and not cleanup_errors and restored == {"hud": True, "cluster": True}
        report = {"pass": success, "cases": cases, "transactions": transactions, "failure": failure,
                  "cleanup_errors": cleanup_errors, "whole_display_restored": restored,
                  "profile_sha256": digest(profile), "rectangle": RECTANGLE,
                  "baseline_dimensions": baseline_sizes,
                  "scope": "Synthetic candidate formatter/rendered frames through existing external Guidance ingress to unchanged receiver application. No DME, native menu, fullworker handoff, live availability, or physical latency claim."}
        (args.output / "result.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"pass": success, "matched_frames": sum(c["matched"] for c in cases), "cleanup_errors": cleanup_errors, "restored": restored, "failure": failure}))
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
