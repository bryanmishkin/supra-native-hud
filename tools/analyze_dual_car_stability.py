#!/usr/bin/env python3
"""Offline, hash-pinned incident accounting; never contacts a vehicle.

Detail and critical streams overlap. Merge worker exits by resident generation,
resident PID and worker-start sequence, retaining every provenance.
Generation attribution is an explicit installation-history input, not a hash
claim about the executable that produced each record.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def records(data, source):
    good, errors = [], []
    for line, raw in enumerate(data.splitlines(keepends=True), 1):
        if not raw.endswith(b"\n"):
            errors.append(dict(file=source, line=line, error="incomplete final line"))
            continue
        try:
            event = json.loads(raw)
            if not isinstance(event, dict):
                raise ValueError("not an object")
        except (ValueError, UnicodeError):
            errors.append(dict(file=source, line=line, error="invalid JSON object"))
            continue
        good.append((event, dict(file=source, line=line)))
    return good, errors


def merge_exits(generation, rows):
    merged = {}
    for event, provenance in rows:
        if not event.get("worker_exit"):
            continue
        key = (generation, event["pid"], event["starts"])
        if key not in merged:
            merged[key] = dict(generation=generation, pid=event["pid"],
                               starts=event["starts"], reason=event["reason"],
                               wall_epoch=event.get("wall_epoch"),
                               monotonic_ms=event["monotonic_ms"],
                               frames=event["frames"], cleanup_proven=event["cleanup_proven"],
                               term_signal=event.get("term_signal"), provenance=[])
        item = merged[key]
        if any(item[k] != event.get(k) for k in ("reason", "frames", "cleanup_proven", "term_signal")):
            raise ValueError("conflicting exit evidence")
        item["provenance"].append(provenance)
    return list(merged.values())


def merge_terminals(generation, rows):
    merged = {}
    for event, provenance in rows:
        if not event.get("resident_terminal"):
            continue
        key = (generation, event["pid"])
        if key not in merged:
            merged[key] = dict(event, generation=generation, provenance=[])
        item = merged[key]
        if any(item[k] != event[k] for k in ("fault", "cleanup_proven")):
            raise ValueError("conflicting terminal evidence")
        item["provenance"].append(provenance)
    return list(merged.values())


def analyze(collection, first_generation, trial_dir=None, trial_manifest=None):
    manifest_bytes = (collection / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    sources, verified = {}, 0
    for r in manifest["files"]:
        for field, digest in (("stdout", "sha256"), ("stderr", "stderr_sha256")):
            name = r[field]
            if Path(name).name != name:
                raise ValueError("nonlocal raw filename")
            data = (collection / "raw" / name).read_bytes()
            if sha(data) != r[digest]:
                raise ValueError("raw hash mismatch: " + name)
            verified += 1
        if r.get("source_path") and r.get("read_status") == "ok":
            sources[r["source_path"]] = r
    def read(r):
        return (collection / "raw" / r["stdout"]).read_bytes()
    trips, all_exits, all_snapshots, terminals, parse_errors = [], [], [], [], []
    for path, r in sorted(sources.items()):
        if "/trips-v22/" not in path or not path.endswith(".start.json"):
            continue
        meta = json.loads(read(r)); generation = meta["generation"]
        if generation < first_generation:
            continue
        rows, coverage = [], []
        for suffix in (".previous.jsonl", ".jsonl", ".critical.previous.jsonl", ".critical.jsonl"):
            record = sources.get(path[:-11] + suffix)
            if record is None:
                coverage.append(dict(suffix=suffix, available=False)); continue
            batch, errors = records(read(record), record["stdout"])
            rows.extend(batch); parse_errors.extend(errors)
            valid_clock = [e["wall_epoch"] for e, _ in batch if e.get("wall_epoch", 0) >= 1700000000]
            coverage.append(dict(suffix=suffix, available=True, file=record["stdout"],
                                 sha256=record["sha256"], records=len(batch),
                                 reported_drops=sum(e.get("dropped_records", 0) for e, _ in batch),
                                 rotations=sum(bool(e.get("segment_rotated")) for e, _ in batch),
                                 valid_wall_begin=min(valid_clock, default=None),
                                 valid_wall_end=max(valid_clock, default=None)))
        exits = merge_exits(generation, rows); all_exits.extend(exits)
        seen = set(); snapshots = []; terminal = merge_terminals(generation, rows); diagnostics = []
        for e, provenance in rows:
            # Paired journals may differ only in append time/drop counter.
            category = next((k for k in ("rpm_exit_state", "diagnostic_session_event") if e.get(k)), None)
            if category is None:
                continue
            key = (category, e.get("pid"), e.get("snapshot_ms", e.get("monotonic_ms")),
                   e.get("reason"), e.get("diagnostic_session_event"))
            if key in seen:
                continue
            seen.add(key)
            if category == "rpm_exit_state":
                item = dict(generation=generation, reason=e["reason"], stage=e["stage"],
                            wall_epoch=e.get("wall_epoch"), snapshot_ms=e["snapshot_ms"],
                            frame_age_ms=e["snapshot_ms"]-e["frame_sample_ms"],
                            cache_age_ms=e["snapshot_ms"]-e["latest_sample_ms"],
                            cache_valid=e["latest_sample_valid"], pending=e["pending"],
                            poll_send_in_flight=e["poll_send_in_flight"],
                            poll_send_function=e["poll_send_function"], provenance=provenance)
                snapshots.append(item)
            else:
                diagnostics.append(dict(generation=generation, **e, provenance=provenance))
        all_snapshots.extend(snapshots); terminals.extend(terminal)
        trips.append(dict(generation=generation, start=meta, streams=coverage, exits=exits,
                          diagnostics=diagnostics, terminal=terminal))
    trials = []
    if trial_dir is not None:
        pinned = json.loads(trial_manifest.read_bytes())
        known = {e["path"]: e for e in pinned["entries"]}
        for slot in (6, 7):
            rows = []; identities = []
            for suffix in (".start.json", ".jsonl", ".critical.jsonl"):
                name = "trip-" + str(slot) + suffix; data = (trial_dir / name).read_bytes()
                entry = known["car/boot-evidence/" + name]
                if len(data) != entry["bytes"] or sha(data) != entry["sha256"]:
                    raise ValueError("trial hash mismatch: " + name)
                identities.append(dict(file=name, bytes=len(data), sha256=sha(data)))
                batch, errors = records(data, name); rows.extend(batch); parse_errors.extend(errors)
            meta = next(e for e, _ in rows if e.get("trip_start"))
            selected = [(e, p) for e, p in rows if e.get("rpm_exit_state") or e.get("diagnostic_exit_state")]
            trials.append(dict(generation=meta["generation"], inputs=identities,
                               exit_snapshots=[dict(e, provenance=p) for e, p in selected],
                               exits=merge_exits(meta["generation"], rows),
                               resident_terminal_present=any(e.get("resident_terminal") for e, _ in rows)))
    return dict(schema=1, manifest_sha256=sha(manifest_bytes), verified_raw_files=verified,
                first_attributed_generation=first_generation,
                version_attribution="Installation chronology; no executable hash in individual trip records",
                trips=sorted(trips, key=lambda x:x["generation"]),
                unique_exit_counts=dict(collections.Counter(e["reason"] for e in all_exits)),
                stale_frame_snapshots=[e for e in all_snapshots if e["reason"]=="RPM stale"],
                recovered_display_snapshots=[e for e in all_snapshots if e["reason"]=="display_transport:read reply recovered"],
                terminals=terminals, trials=trials, parse_errors=parse_errors,
                limitations=["Finite retained windows, rotation and reported drops prevent complete-trip or universal absence claims.",
                             "Uninitialized boot wall clock is not a 1999 drive; use per-boot monotonic times.",
                             "Handoff event names do not distinguish actual navigation from every other factory request.",
                             "Receipt age is not ECU acquisition or optical latency.",
                             "Post-reboot system messages are not the missing pre-reboot crash trace."])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--first-generation",type=int,required=True)
    p.add_argument("--trials",type=Path);p.add_argument("--trial-manifest",type=Path)
    a=p.parse_args()
    if bool(a.trials)!=bool(a.trial_manifest):p.error("trial directory and pinned manifest required together")
    result=analyze(a.collection,a.first_generation,a.trials,a.trial_manifest)
    with a.output.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
    print(json.dumps(dict(verified_raw_files=result["verified_raw_files"],
                         trips=len(result["trips"]),unique_exit_counts=result["unique_exit_counts"],
                         parse_errors=len(result["parse_errors"]))))
if __name__=="__main__":main()
