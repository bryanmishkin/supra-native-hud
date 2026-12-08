#!/usr/bin/env python3
"""Run the actual diagnostic readers and HudCore against bounded loopback faults.

This acquisition-only fixture does not acquire a HUD resource or execute the
worker handoff, display ownership, factory monitor, QNX, receiver, or DME.
It needs a C++ compiler and libpcap development files; no private profile or
firmware is needed. The sole endpoint is 127.0.0.1:16801. Run cases serially.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time


CASES = (
    "normal", "fragmented", "alive", "gateway-error", "unknown-zero",
    "oversized", "duplicate-reply", "wrong-did", "late-reply",
    "recorded-sequence", "sustained", "close-after-reply",
)
SCOPE = (
    "Actual production DiagnosticSession, BoostReader, ManualGearReader and "
    "HudCore execute against the existing diagnostic fault peer. No display "
    "resource acquisition, factory monitor, handoff control, receiver, QNX or "
    "DME execution. Only 127.0.0.1:16801 is used."
)
FIXTURE_CORRECTIONS = (
    "Record only Present actions; no-update actions do not mean unavailable.",
    "Explicit 100 ms core configuration matching the tested worker.",
    "TCP_NODELAY on the peer isolates fragmentation from delayed ACK/Nagle; "
    "the production pressure-pair deadline is unchanged.",
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pcap_flags(prefix):
    if prefix is None:
        return []
    prefix = prefix.resolve()
    include = prefix / "include"
    if not ((include / "pcap.h").is_file() or (include / "pcap/pcap.h").is_file()):
        raise ValueError("--pcap-prefix must contain include/pcap.h or include/pcap/pcap.h")
    candidates = [prefix / "lib", prefix / "lib64"]
    candidates.extend(sorted((prefix / "lib").glob("*")))
    for lib in candidates:
        if lib.is_dir() and any((lib / name).is_file() for name in ("libpcap.so", "libpcap.dylib", "libpcap.a")):
            return ["-I" + str(include), "-L" + str(lib), "-Wl,-rpath," + str(lib)]
    raise ValueError("No linkable libpcap library beneath --pcap-prefix")


def source_hashes(root, fixture):
    # Include the source/header set, not just the top-level translation units.
    paths = {root / "tools/supra_standalone.cpp", root / "tests/factory_rpm_stub.cpp"}
    paths.update(root / "tests" / name for name in (
        "v221_diagnostic_stability.py", "v22_integration.py", "standalone_integration.py"))
    for directory in (root / "src", root / "vendor/nbt/src"):
        paths.update(p for p in directory.rglob("*") if p.suffix in (".cpp", ".hpp", ".h", ".inc"))
    result = {str(p.relative_to(root)): digest(p) for p in sorted(paths) if p.is_file()}
    result["fixture:tests/metric_reader_component.cpp"] = digest(fixture)
    result["runner:tools/metric_inventory/run_reader_fault_tests.py"] = digest(Path(__file__))
    return result


def inspect_result(case, process, peer, destination, unique_keys):
    rows = [json.loads(line, object_pairs_hook=unique_keys) for line in process.stdout.splitlines()]
    trace = [json.loads(line, object_pairs_hook=unique_keys)
             for line in (destination / "pressure.jsonl").read_text().splitlines()]
    failures = [row for row in trace if row.get("boost_event") == "failure"]
    recoveries = [row for row in trace if row.get("boost_event") == "recovered"]
    errors = []
    if process.returncode != 0:
        errors.append("component exit " + str(process.returncode))
    errors.extend(peer.errors)
    if not rows or not rows[-1]["boost_valid"]:
        errors.append("missing final fresh boost")
    numeric = [row for row in rows if row["boost_valid"]]
    if not numeric:
        errors.append("no numeric boost")
    for row in numeric:
        if not (0 <= row["at"] - row["absolute_ms"] <= 300 and
                0 <= row["at"] - row["ambient_ms"] <= 300):
            errors.append("freshness violation")
    if case in ("normal", "fragmented", "alive") and (failures or peer.connections != 1):
        errors.append("normal persistent session failed")
    if case == "gateway-error" and not any(row["reason"] == "gateway_incorrect_control_word" for row in failures):
        errors.append("gateway error not classified")
    if case in ("unknown-zero", "oversized") and not any(row["reason"] == "pressure frame length" for row in failures):
        errors.append("invalid length not rejected")
    if case == "wrong-did" and not any(row["reason"] == "response_did" for row in failures):
        errors.append("wrong DID not rejected")
    if case in ("late-reply", "recorded-sequence", "sustained") and not (failures and recoveries and peer.connections >= 2):
        errors.append("failure recovery missing")
    if case == "duplicate-reply" and (failures or peer.connections != 2):
        errors.append("duplicate stream was not replaced cleanly")
    if case == "sustained" and all(row["boost_valid"] for row in rows):
        errors.append("sustained outage never expired")
    return dict(exit_code=process.returncode, requests=len(peer.order), connections=peer.connections,
                pressure_failures=len(failures), recovery_events=len(recoveries), iterations=len(rows),
                numeric_outputs=len(numeric), final_boost_valid=rows[-1]["boost_valid"] if rows else False,
                errors=errors, passed=not errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New results directory; refuses overwrite")
    parser.add_argument("--compiler", default="g++", help="C++ compiler executable")
    parser.add_argument("--pcap-prefix", type=Path, help="Optional libpcap installation prefix containing include/ and lib/")
    parser.add_argument("--source-root", type=Path, default=Path(__file__).resolve().parents[2],
                        help="Production source checkout; defaults to this repository")
    parser.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
    args = parser.parse_args()
    root = args.source_root.resolve()
    fixture = Path(__file__).resolve().parents[2] / "tests/metric_reader_component.cpp"
    if not (root / "tools/supra_standalone.cpp").is_file():
        parser.error("--source-root must contain tools/supra_standalone.cpp")
    if len(set(args.cases)) != len(args.cases):
        parser.error("Duplicate cases are not allowed")
    try:
        dependency_flags = pcap_flags(args.pcap_prefix)
    except ValueError as error:
        parser.error(str(error))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root / "tests"))
    from v221_diagnostic_stability import Peer as OriginalPeer, unique_keys

    class Peer(OriginalPeer):
        def rpm(self, connection):
            connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            return super().rpm(connection)

    executable = output / "reader-component"
    command = [args.compiler, "-std=c++98", "-Wall", "-Wextra", "-Werror",
               "-Wno-error=misleading-indentation", "-O2", "-DSUPRA_TEST",
               "-DSUPRA_FACTORY_RPM", "-DSUPRA_V22", "-DSUPRA_V23",
               "-I" + str(root), "-Ivendor/nbt/src", "-Isrc"]
    command += dependency_flags + [
        "src/hud_core.cpp", "src/tach_bitmap.cpp", "src/standalone_wire.cpp",
        "src/navigation_guard.cpp", "tests/factory_rpm_stub.cpp", str(fixture),
        "-lpcap", "-pthread", "-o", str(executable)]
    report = dict(scope=SCOPE, fixture_corrections=FIXTURE_CORRECTIONS,
                  bind_address="127.0.0.1", bind_port=16801, case_seconds=6,
                  child_timeout_seconds=12, build_timeout_seconds=90,
                  build_argv=command, source_sha256=source_hashes(root, fixture), results=[])
    revision = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
    report["source_commit"] = revision.stdout.strip() if revision.returncode == 0 else None

    def save():
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")

    try:
        process = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=90)
        (output / "build.stdout").write_text(process.stdout)
        (output / "build.stderr").write_text(process.stderr)
        report["build_exit_code"] = process.returncode
        if process.returncode:
            save()
            return 1
        report["binary_sha256"] = digest(executable)
        save()
        for case in args.cases:
            destination = output / case
            destination.mkdir()
            peer = Peer(case, destination)
            started = time.monotonic()
            row = dict(case=case, started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
            try:
                listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                peer.sockets.append(listener)
                listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                listener.bind(("127.0.0.1", 16801))
                listener.listen()
                listener.settimeout(.1)
                thread = threading.Thread(target=peer.serve, args=(listener, peer.rpm), daemon=True)
                thread.start()
                peer.threads.append(thread)
                env = dict(os.environ, SUPRA_TEST_ISOLATED_PORTS="1",
                           SUPRA_V2_BOOST_ERRORS=str(destination / "errors"),
                           SUPRA_V22_TRIP_BASE=str(destination / "trip"))
                for suffix in (".lock", ".jsonl", ".previous.jsonl"):
                    path = destination / ("trip" + suffix)
                    path.touch()
                    path.chmod(0o600)
                argv = [str(executable), str(destination / "pressure.jsonl"), "6"]
                row["argv"] = argv
                process = subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True, timeout=12)
                (destination / "stdout").write_text(process.stdout)
                (destination / "stderr").write_text(process.stderr)
                row.update(inspect_result(case, process, peer, destination, unique_keys))
            except Exception as error:
                row.update(errors=[repr(error)], passed=False)
            finally:
                peer.close()
                (destination / "requests.json").write_text(json.dumps(peer.sent, indent=2) + "\n")
            row["duration_seconds"] = round(time.monotonic() - started, 3)
            report["results"].append(row)
            save()
            print(json.dumps(row), flush=True)
        report["source_unchanged"] = report["source_sha256"] == source_hashes(root, fixture)
        report["passed"] = report["source_unchanged"] and all(row["passed"] for row in report["results"])
        save()
        return 0 if report["passed"] else 1
    except Exception as error:
        report.update(error=repr(error), passed=False)
        save()
        raise


if __name__ == "__main__":
    sys.exit(main())
