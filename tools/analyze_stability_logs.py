#!/usr/bin/env python3
"""Offline analysis of a hash-verified logs-only collection. Never contacts a car.

Trip and persistent boost journals are separate evidence sources, not summed.
Only complete JSON lines are interpreted. Original file/line provenance is kept.
"""
import argparse
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo


def digest(data):
    return hashlib.sha256(data).hexdigest()


def lines(data, source):
    rows, malformed, partial = [], 0, 0
    for number, line in enumerate(data.splitlines(keepends=True), 1):
        if not line.endswith(b"\n"):
            partial += 1
            continue
        try:
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError("not an object")
            rows.append((value, {"file": source, "line": number}))
        except (ValueError, UnicodeError):
            malformed += 1
    return rows, {"malformed_complete_lines": malformed, "partial_lines": partial}


def rpm_exit_class(reason):
    if reason == "rpm_transport:factory feed stale":
        # The source reader can expire its previous-sample deadline before
        # inspecting a newer cache entry. The label alone does not prove loss.
        return "source_reader_deadline_rejected"
    if reason == "RPM stale":
        return "display_frame_sample_age_rejected"
    return "other"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection", type=Path, help="Directory containing logs/manifest.json")
    ap.add_argument("output", type=Path, help="New JSON file; refuses overwrite")
    ap.add_argument("--start", required=True, help="ISO time with UTC offset")
    ap.add_argument("--end", required=True, help="ISO time with UTC offset, exclusive")
    args = ap.parse_args()
    start, end = (dt.datetime.fromisoformat(x).timestamp() for x in (args.start, args.end))
    assert end > start
    tz = ZoneInfo("America/Chicago")

    def wall(epoch):
        return dt.datetime.fromtimestamp(epoch, tz).isoformat() if epoch is not None else None

    def inside(event):
        return start <= event.get("wall_epoch", 0) < end

    manifest_bytes = (args.collection / "logs/manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    sources = {}
    verified = 0
    for record in manifest["files"]:
        for field, hash_field in (("stdout", "sha256"), ("stderr", "stderr_sha256")):
            name = record[field]
            if Path(name).name != name:
                raise ValueError("non-local raw filename")
            data = (args.collection / "logs/raw" / name).read_bytes()
            if digest(data) != record[hash_field]:
                raise ValueError("raw hash mismatch: " + name)
            verified += 1
        if record.get("read_status") == "ok" and record.get("source_path"):
            sources.setdefault(record["source_path"], record)

    def raw(record):
        return (args.collection / "logs/raw" / record["stdout"]).read_bytes()

    trips = []
    for path, record in sorted(sources.items()):
        if "/trips-v22/" not in path or not path.endswith(".start.json"):
            continue
        meta = json.loads(raw(record))
        base = path[:-len(".start.json")]
        rows, parse = [], []
        for suffix in (".previous.jsonl", ".jsonl"):
            rec = sources[base + suffix]
            batch, quality = lines(raw(rec), rec["stdout"])
            rows.extend(batch)
            parse.append({"file": rec["stdout"], "sha256": rec["sha256"], **quality})
        timed = [e["wall_epoch"] for e, _ in rows if "wall_epoch" in e]
        exits = [(e, p) for e, p in rows if e.get("worker_exit")]
        selected = [(e, p) for e, p in exits if inside(e)]
        sizes = collections.Counter()
        for e, _ in rows:
            kind = ("worker_exit" if e.get("worker_exit") else
                    "boost_" + e["boost_event"] if "boost_event" in e else
                    "gear" if "gear_event" in e else
                    "diagnostic_session" if "diagnostic_session_event" in e else "other")
            sizes[kind] += len(json.dumps(e, separators=(",", ":")).encode()) + 1
        trips.append({
            "generation": meta["generation"], "started": wall(meta["wall_epoch"]),
            "retained_begin": wall(min(timed) if timed else None),
            "retained_end": wall(max(timed) if timed else None),
            "records": len(rows), "parse": parse,
            "rotation_markers": sum(bool(e.get("segment_rotated")) for e, _ in rows),
            "reported_drops_sum": sum(e.get("dropped_records", 0) for e, _ in rows),
            "exit_reasons_whole_retained_session": dict(collections.Counter(e["reason"] for e, _ in exits)),
            "exit_reasons_selected_window": dict(collections.Counter(e["reason"] for e, _ in selected)),
            "selected_exits": [{"time": wall(e["wall_epoch"]), "starts": e["starts"],
                                "reason": e["reason"], "rpm_exit_class": rpm_exit_class(e["reason"]), "frames": e["frames"],
                                "cleanup_proven": e["cleanup_proven"],
                                "term_signal": e.get("term_signal"), **p} for e, p in selected],
            "canonical_event_bytes_by_category": dict(sizes),
        })
        # Critical journals retain exits independently of high-volume detail.
        # Report them separately: overlapping events must never be summed.
        critical_rows, critical_parse = [], []
        for suffix in (".critical.previous.jsonl", ".critical.jsonl"):
            rec = sources.get(base + suffix)
            if rec is None:
                continue
            batch, quality = lines(raw(rec), rec["stdout"])
            critical_rows.extend(batch)
            critical_parse.append({"file": rec["stdout"], "sha256": rec["sha256"], **quality})
        critical_exits = [(e, p) for e, p in critical_rows if e.get("worker_exit")]
        snapshots = []
        for e, provenance in critical_rows:
            if not e.get("rpm_exit_state"):
                continue
            snapshots.append({
                "time": wall(e.get("wall_epoch")), "reason": e.get("reason"),
                "stage": e.get("stage"), "snapshot_ms": e.get("snapshot_ms"),
                "frame_sample_ms": e.get("frame_sample_ms"),
                "latest_sample_ms": e.get("latest_sample_ms"),
                "latest_sample_valid": e.get("latest_sample_valid"), **provenance})
        trips[-1]["critical"] = {
            "available": bool(critical_parse), "parse": critical_parse,
            "records": len(critical_rows),
            "reported_drops_sum": sum(e.get("dropped_records", 0) for e, _ in critical_rows),
            "rotation_markers": sum(bool(e.get("segment_rotated")) for e, _ in critical_rows),
            "worker_exit_sequence": [e.get("starts") for e, _ in critical_exits],
            "exit_reasons_whole_retained_session": dict(collections.Counter(e["reason"] for e, _ in critical_exits)),
            "exit_reasons_selected_window": dict(collections.Counter(e["reason"] for e, _ in critical_exits if inside(e))),
            "rpm_exit_snapshots": snapshots,
            "scope": "Separate critical stream; do not add its overlapping exits to detail counts."}

    persistent, persistent_parse = [], []
    for path, rec in sources.items():
        if Path(path).name not in ("boost-errors.jsonl.previous", "boost-errors.jsonl"):
            continue
        batch, quality = lines(raw(rec), rec["stdout"])
        persistent.extend(batch)
        persistent_parse.append({"file": rec["stdout"], "sha256": rec["sha256"], **quality})
    persistent.sort(key=lambda item: (item[0].get("wall_epoch", 0), item[0].get("monotonic_ms", 0)))
    chosen = [(e, p) for e, p in persistent if inside(e)]
    counter = collections.Counter((e["boost_event"], e.get("stage"), e.get("reason")) for e, _ in chosen)
    # Group within this bounded wall-time window AND worker lifetime, not PID alone.
    first, episodes = {}, []
    for e, p in chosen:
        key = (e["worker_pid"], e["reader_start_ms"])
        if e["boost_event"] == "failure":
            first.setdefault(key, (e, p))
        elif e["boost_event"] == "recovered" and key in first:
            f, fp = first.pop(key)
            episodes.append({"first_retained_failure": wall(f["wall_epoch"]),
                             "recovery": wall(e["wall_epoch"]),
                             "observed_interval_ms": e["monotonic_ms"] - f["monotonic_ms"],
                             "old_pair_age_at_recovery_ms": e["monotonic_ms"] - e["last_good_absolute_ms"] if e["last_good_absolute_ms"] else None,
                             "first_failure": fp, "recovery_record": p})
    faults = []
    for path, rec in sources.items():
        if not Path(path).name.startswith("fault-recent-") or not path.endswith(".json"):
            continue
        f = json.loads(raw(rec))
        batch, quality = lines(f.get("active.jsonl", "").encode(), rec["stdout"] + ":active.jsonl")
        frames = [e for e, _ in batch if e.get("frame_selected")]
        result = []
        for line in f.get("worker.result", "").splitlines():
            try:
                value = json.loads(line)
                if isinstance(value, dict):
                    result.append(value)
            except ValueError:
                pass
        faults.append({"file": rec["stdout"], "sha256": rec["sha256"],
                       "time": wall(f["wall_epoch"]), "starts": f["worker_starts"],
                       "result": result[-1] if result else None,
                       "embedded_tail_quality": quality,
                       "last_selected_frame": frames[-1] if frames else None,
                       "last_sample_age_at_snapshot_ms": f["monotonic_ms"] - frames[-1]["sample_ms"] if frames else None,
                       "selected_ack_max_ms": max((e["source_to_ack_ms"] for e in frames), default=None)})
    output = {"schema": 1, "collection_manifest_sha256": digest(manifest_bytes),
              "verified_raw_files": verified, "window": {"start": args.start, "end_exclusive": args.end},
              "trips": sorted(trips, key=lambda t: t["generation"]),
              "persistent_boost": {"parse": persistent_parse, "selected_records": len(chosen),
                  "counts": [{"event": k[0], "stage": k[1], "reason": k[2], "count": v} for k, v in sorted(counter.items())],
                  "late_validation": [{"time": wall(e["wall_epoch"]), "elapsed_ms": e["elapsed_ms"], **p} for e, p in chosen if e.get("reason") == "response_late"],
                  "recovered_episodes": episodes, "unclosed_selected_episodes": len(first)},
              "recent_fault_snapshots": faults,
              "limits": ["Source-reader expiry can precede checking a newer cache; it does not establish missing RPM replies. Display-frame age failure does not establish missing RPM replies.",
                         "Files were read sequentially, not as an atomic system snapshot.",
                         "Rotation/coalescing may omit events even when dropped_records is zero.",
                         "Boost and trip events overlap and must not be summed.",
                         "No synchronized display video; log events are not measured visible blink durations."]}
    with args.output.open("x") as out:
        json.dump(output, out, indent=2)
        out.write("\n")
    print(json.dumps({"output": str(args.output), "verified_raw_files": verified,
                      "trips": len(trips), "selected_persistent_boost_records": len(chosen)}))


if __name__ == "__main__":
    main()
