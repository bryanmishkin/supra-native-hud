# Next car visit: preserve the 10 December stability logs

**Completed10December2026.** The [collection report](STABILITY-LOG-COLLECTION-2026-12-10.md) records139 completed reads, verified original bytes and closed SSH. This document is the executed plan, not a request for another visit.

**Collection only.** Pull surviving logs for the morning drive before any restart, new tests, installation or settings changes. Ramp remains prepared but on hold. The car is disconnected during this preparation.

## Owner report and incident window

On 10 December the owner reported a markedly improved drive, approximately **7:30–8:05 a.m. America/Chicago** (13:30–14:05 UTC). The performance display still disappeared and returned; factory speed stayed visible. Boost flickered frequently later in the drive. The HUD survived the trip or recovered after disappearing. Exact flicker times and whether boost changed to dashes versus disappearing are not established. This is an owner observation, not newly collected telemetry or proof that the repair is fully stable.

Retain every surviving journal and rotation. Restrict analysis to the incident window only after preservation; allow clock uncertainty and nearby boot/shutdown events. Do not discard earlier trips just because they fall outside this window.

## At the car

1. Park, connect ENET to the Mac and leave iDrive awake. Do not perform an iDrive restart or start a new diagnostic experiment before collection. An engine start, rev test, gear exercise and drive are not prerequisites for copying logs.
2. Verify the current Ethernet source and routes using the last successful documented connection workflow. The diagnostic gateway and SSH endpoint are distinct; never reuse a stale source address. Navigation guidance does not enable SSH. This collection tool requires an existing verified authenticated SSH master and performs no access enablement itself.
3. Run the dedicated collector from the current checkout, using a fresh timestamped private Mac output directory. It uses the repaired `handoff-20261209` baseline and the unchanged production 2.1 menu. No healthy-worker prerequisite: preserve faulted/stopped evidence first and report identity mismatches without rewriting anything.
4. Verify every returned stdout/stderr hash and the manifest locally. Report unavailable files, timeouts and rotation explicitly. Preserve partial results if access fails; do not restart or delete logs to get a cleaner result. A second attempt uses a new directory.
5. Once the evidence is local and verified, end the collection and disconnect. No Ramp installation, rollback, settings changes, fault reset, telemetry probe, MOST recording, restart, handoff test or five-minute stability test is part of this visit. Back up privately and analyze offline. Close only an SSH session owned by this work; the collector never terminates a borrowed master.

Use `python3 tools/collect_hud_stability_logs.py` for the offline inventory. The future authorized collection command is:

```sh
python3 tools/collect_hud_stability_logs.py --execute \
  --ssh-socket "$VERIFIED_SSH_SOCKET" --head "$VERIFIED_HU_ADDRESS" \
  --output "$NEW_PRIVATE_LOG_DIRECTORY"
```

These variables must come from the current verified session, not the old session's socket or Ethernet source. The collector creates the output directory itself and refuses an existing one before opening the session. It reads only known regular files, rejects symlinks/special files and does not open device nodes or live handoff sockets. It makes no target writes, uploads or diagnostic requests. Existing operating-system logging of an authenticated session is outside that claim.

## Evidence order and coverage

The collector extends the previously used incident collector with **139 planned read records**:

- Initial target/clock identity; activation, fault, gate, supervisor/worker, admission, heartbeat and handoff state.
- Current/previous worker and pressure journals; hook log; retained startup PCAP; failed request/reply bytes.
- The repaired supervisor's `coverage-failure.json`, `failed-factory-observed.bin` and `failed-factory-presend.bin`, absent from the older collector's list.
- Both persistent boost-error rotations; seven saved preferences; all 16 trip slots with start metadata and both segments, plus the journal index.
- Process arguments, interfaces/routes/connections, directory metadata and free space; exact repaired binary/configuration and current menu identities.
- A second passive state/preferences/clock/process inventory to expose progression, restarts or rotations during the pull. This is not a visual-health assertion or a driven test.

Each command retains original output/error bytes, source path, return code, Mac UTC and monotonic brackets, lengths and SHA-256. Timeout outputs remain partial; unattempted records are listed. The read-loop budget is 120 seconds with at most 20 seconds per command; this is a cutoff, not a promised visit length or a bound on local file persistence. A target file can rotate or change while being read: this is not an atomic snapshot. All identity checks must actually finish before a complete identity result is reported.

Persistent retention is 16 supervisor sessions, not necessarily 16 drives, with two 256 KiB segments per slot. RAM evidence can disappear at reboot; persistent records can rotate or contain coalesced/dropped events. Copying every available file does not prove complete coverage of the 35-minute drive. No new recorder is installed to change those limits.

The existing hook trace stops appending after its size threshold of roughly 64 KiB; the startup PCAP is bounded to 2 MiB. Neither is a promised continuous recording of the later drive. Missing later events in those files cannot establish that no handoff occurred.

## Offline analysis after collection

Keep two findings separate:

| Symptom | Correlate from original records | Avoid claiming |
| --- | --- | --- |
| Entire performance display disappears and recovers | Worker exits and clean-stop reasons, worker-start/PID changes, factory navigation/radio admission, coverage failure and repaired hook retry/recovery events, RPM freshness and transport state | That every disappearance was a process crash or that the owner necessarily started navigation |
| Boost flickers while the row remains | `boost_visible`, pair validity and original absolute/ambient sample timestamps, diagnostic transport, request/reply latency, failures/recovery, retry windows and coalescing/loss counts | That historical HSFZ refusal explains the new MOST route, or that a logged frame is proof of physical scanout |

Use trip generation, process/reader identity and valid wall-clock anchors; do not combine unrelated monotonic clocks or treat an unset boot clock as a trustworthy timestamp. Keep raw captures and journals intact. Existing `summarize_trip_logs.py` and `summarize_boost_diagnostics.py` operate on verified copies; retain per-source provenance and review their finite-window/count limitations. Do not suppress factory-priority or freshness guards to hide a flicker.

## Offline readiness

The dedicated collector passed **13 focused tests**: default offline mode, refusal to overwrite, faulted/missing-worker collection, current hash/coverage inventory, all trip slots, regular-file/read-only command scope, dropped connection, partial timeout output, wrong target, symlink/special-file refusal, original bytes/hashes, session failure, deadline and interrupted collection.

It was also replayed against **116 hash-verified original command records** from the pre-repair 9 December session. There were 136 historical-response uses, including repeated snapshots; the three newly requested repair files were explicitly marked unavailable in that historical fixture. The old supervisor/hook correctly failed the repaired hash checks, while logs were still preserved. Replayed repeated snapshots do not demonstrate current progress, QNX execution or morning-drive coverage. [Prepared evidence](evidence/stability-log-prep-20261210.json).

[Verified private recovery](evidence/stability-log-prep-recovery-20261210.json) retains source, test outputs, historical replay and the incremental Git bundle. All 302 downloaded archive members matched their saved hashes.
