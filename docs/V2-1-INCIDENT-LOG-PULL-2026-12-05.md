# First action next session: preserve Saturday’s four-drive logs

## Owner observation — not yet corroborated by logs

Reported 5 December 2026, America/Chicago: ride in the **9 a.m. hour**, approximately **15 minutes each way**. The boost reading was unavailable throughout the ride. Our **performance row** occasionally disappeared and returned; the owner confirmed that factory speed remained visible. Exact departure/return times, frequency and durations of the disappearances are not known. Do not assume this was loss of physical engine boost, a factory display reset, a normal handoff, or a confirmed worker crash.

**Owner update, 7 December:** Saturday5 December included **four drives**, including a later round trip to a friend's house. The owner says all four contain error data. Preserve the complete surviving records across all four; the earlier9 a.m./15-minute observations describe only the first round trip. The later departure/return times and individual symptoms remain unconfirmed. Do not assign the first trip's duration to the later trips or assume four separate trip-log files exist.

## Before the owner starts the car

Connect ENET and try the established read-only connection with the **engine off**, after the head unit wakes normally. Do not request an engine start, manual iDrive restart or another drive before the first copies. If normal wake does not provide access, establish what is actually missing before requesting a power-state change. A natural wake may already create new runtime records; record it and retrieve promptly. This does not guarantee Saturday's volatile RAM files survived the intervening sleep.

The current MOST startup draft is **rejected**, not ready to run: see [7 December native qualification](V3-MOST-STARTUP-QUALIFICATION-2026-12-07.md). No startup experiment or configuration change is part of this log pull. Keep the gear check separate and after evidence preservation; do not report MOST completion if deferred.

Expected installation is repaired V2.1: resident `c7f671c4…`, worker `7001ed54…`, exact manifest `2d9812d9…`. The owner called it V2; verify the installed identities at collection rather than assuming the label. No new car connection or log collection occurred during this preparation. Installed software is unchanged.

## Collection comes before any restart, MOST experiment or gear reads

Use the established parked connection and a **new timestamped Mac evidence directory**. Copy surviving logs first, before a normal iDrive restart, application stop/start, navigation/radio return test, new recorder, startup edit or DME gear request. If access itself requires the established navigation-yield workflow, preserve what can be read first and record the exact intervention/time; do not misattribute that new handoff to the morning incident. Do not initiate an extra diagnostic poller to reproduce boost while preserving original evidence.

This is a read-only incident collection, not a successful-health acceptance gate. A stopped, unavailable or quarantined worker is evidence to retain; it must not prevent collection of the remaining known files. Record missing/unreadable files individually. Never clear fault/disable/arming markers, truncate logs, consume a token or call an application control socket. Do not open `/dev/starter/watchdog` or `/dev/starter/processproblems`.

The existing `tools/v2_upgrade.py` **collect** phase with the corrected private kit verifies the 15 candidate identities and copies its known worker/pressure journals without requiring a healthy worker. Its existing coverage is insufficient alone for flicker analysis: supplement it with the explicit supervisor, fault, gate and factory records below. Other phases such as observe, freeze, arm and commit are not collection operations and must not be used here. If identity verification fails, preserve the mismatch and continue only separately logged reads of these already-known regular evidence files; no write or identity bypass is authorized.

### All four drives: preserve before selecting a time window

Copy **complete surviving files**, including current/previous journals and every retained fault slot. Do not use tail-only output, select only recent errors, filter to9 a.m., or deduplicate before preserving originals. Retain records outside Saturday too: they identify rotation, boots, worker generations and earlier faults. Save a read-only directory inventory/metadata of the two known HUD evidence directories alongside the copies. If it identifies additional regular log generations or temporary journal/status files, preserve those separately after confirming their type and relevance; never follow a symlink or open a socket/device as a log. Do not clear or rename anything on the head unit.

Existing collection helpers are supplemental, not a claim to have copied every file. Record missing, unreadable, changed and truncated files explicitly. Report the coverage of each of the four drives only after examining original timestamps/generations; a successful copy alone cannot establish four-drive coverage.

### Copy order and exact known paths

First take a quick raw snapshot of `/tmp/supra-hud-v1/acceptance.json`, `admission.json`, `heartbeat` and `worker.starts`, recording per-read Mac UTC and monotonic timestamps. Then copy the pressure/worker files before a natural worker transition can replace them, followed immediately by the persistent journals and fault records. Preserve originals even when their JSON is partial or malformed.

| Location | Files to copy if present and regular |
|---|---|
| `/tmp/supra-hud-v1/` | `active.jsonl.pressure.jsonl`, `previous.jsonl.pressure.jsonl`, `active.jsonl`, `previous.jsonl`, `worker.result`, `worker.stderr`, `last-result`, `resident.stderr`, `resident.status`, `hook.log`, `startup.pcap`, `failed-factory-request.bin`, `failed-factory-reply.bin` |
| `/var/opt/supra-hud/v1/` | `boost-errors.jsonl`, `boost-errors.jsonl.previous`, `fault-first.json`, `fault-recent-0.json`, `fault-recent-1.json`, `fault-recent-2.json`, `fault-recent-3.json`, `last-resident.status`, `last-gate-hmi.status`, `last-gate-nav.status` |
| Activation metadata in `/var/opt/supra-hud/v1/` | Metadata and regular-file contents of `enabled`, `disabled`, `armed`, `consumed`, `shift-mode`; do not change any of them |

Use the already demonstrated target `cat`, shell tests/`echo` and metadata commands; do not introduce the unavailable shell `printf` or `rmdir`. Copy only known regular files, never sockets/devices. Retain command, status, stderr, path, metadata, bytes and local SHA-256. Read changing logs a second time into a separately named snapshot and preserve both; stability is not guaranteed while the worker runs. Do not overwrite the first copy or invent an atomic cross-file snapshot.

After the initial evidence is secured, collect the exact repaired-manifest identity check, process identities/arguments, activation/fault state, available RAM5 space, OS/time/uptime and current interfaces/routes/connections using the existing read-only commands. Repeat heartbeat/RPM/worker counters to record whether they advance or whether the worker is currently stopped. A failure is an observed result, not a reason to start or reset it. Record clock uncertainty: the retained head-unit clock/uptime output has not been a trustworthy wall-clock origin; compare boot-relative monotonic times and worker/reader identities, with the owner's approximate 9 a.m. window kept separate.

### What may still survive

Source verification: `src/boost_diagnostics.hpp`, `src/async_boost.inc`, `src/pressure_reader.inc`, `tools/supra_resident.cpp`, and `tools/persistent_boot_gate.c`.

- The persistent boost journal retains current and previous files, each capped at **64 KiB**. It records failures/recoveries with worker PID, reader start, cycle, monotonic/wall times, DID, stage, rejection/error, response bytes, backoff and coalescing/rotation counts. Normal worker/boot cycles retain these files; repeated errors can rotate older ride evidence away. Ordinary writes are not sudden-power-loss proof. Retention failure disables further persistent logging for that worker and reports to worker stderr/RAM journal.
- RAM pressure and display journals truncate their current file after roughly **1 MiB**. A new worker renames active to previous, replacing the earlier previous generation; this is not an all-ride archive. A reboot can lose the entire RAM directory.
- Persistent fault retention is `fault-first.json` plus four rotating recent slots; records can predate the ride, and subsequent events can replace recent slots. First-fault existence is not proof of a new fault this morning. Preserve raw records even if parsing fails. Current counters and last-gate/last-resident files are snapshots, not complete histories.
- The existing resident `startup.pcap` is a bounded capture on **vlan73**, not veom0 and not the requested MOST startup recording. It may stop retaining packets well before the ride. Its name is not evidence that it covers the incident or the internal SocketIPC connection.

If the car has already restarted or slept, still retrieve surviving persistent files and any remaining RAM files. Report actual oldest/newest events and missing windows; do not promise recovery of all four drives or treat absent records as absence of the fault.

## Offline analysis after retrieval

Keep the missing boost and performance-row disappearance as separate symptoms until timing and process evidence connect them.

1. Run the existing `tools/summarize_boost_diagnostics.py` on **copied** current/previous persistent and RAM pressure journals, writing a new output. It preserves file hashes, reports invalid/partial lines and deduplicates copied failure/recovery events. Retain boot/session provenance when interpreting identities; PID or wall time alone is insufficient across reboots.
2. For unavailable boost, examine the exact failed stage and DID (`4205` absolute, `4201` ambient), timeout/EOF/negative reply/validation evidence, partial pairs, sample freshness, backoff, successful recovery and any `boost_log_error`/background exceptions. Do not label a software timeout as a sensor failure. The shared acquisition deadline is 100 ms; code alone does not establish which failure happened on this ride.
3. For the row disappearing, correlate worker result/exit reasons and PIDs with `worker_starts`, `clean_stops`, admission/retry state, navigation/radio commit counters, hook events, fault records and available factory capture. Distinguish an acknowledged factory handoff from clean RPM/input recovery, graphics/resource errors, unexpected worker exit or a supervisor fault. A clean handoff can occur without a persistent fault record; counters alone do not time every visual disappearance.
4. Check whether the same worker remained alive when the row vanished, where surviving evidence permits. The pressure thread owns pressure sockets and its journal, not the display; an unavailable boost sample alone is not designed to withdraw the whole row. That is a source-level distinction, not a diagnosis of this incident. Do not change production retry, arbitration or pressure behavior before examining original evidence.

Save the read-only bundle and hashes **privately to Drive before any later restart/experiment**, and sanitized findings to Git. Report collected/unavailable files, actual covered time/process generations, supported failure category and unresolved visual gaps. Installed repaired V2.1 and exact V2 rollback stay unchanged unless a separate fix/rollback is requested.

## Remaining session order

**0. Preserve and review all surviving evidence for Saturday’s four drives. 1. MOST startup capture only after a different arrangement passes qualification; the current draft is rejected. 2. Separate DME manual-gear diagnostic.** The [existing MOST and gear plan](NEXT-CAR-MOST-AND-GEAR-2026-12-04.md) remains in force. Do not let the planned MOST restart destroy retrievable ride evidence, and do not label either diagnostic result as full-area HUD activation.
