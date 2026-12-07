# Next car session: MOST startup first, separate DME gear observation second

**Superseding 7 December qualification:** [the provider-owned timed startup draft is rejected](V3-MOST-STARTUP-QUALIFICATION-2026-12-07.md). Native load-failure and pre-readiness-exit controls do not release MOST. Do not install the historical draft below. Morning log preservation remains first; gear remains separate.

[Verified GitHub and private Drive recovery](NEXT-CAR-MOST-AND-GEAR-BACKUP-2026-12-04.md).

**Both tasks are retained. MOST startup capture is not yet qualified for a vehicle attempt. The separate DME diagnostic is prepared.** Do not turn a manual midstream recording into completion of task 1, and do not restart the head unit hoping a manually launched recorder will survive.

**5 December addition — step 0 before both tasks:** [pull surviving morning-ride logs](V2-1-INCIDENT-LOG-PULL-2026-12-05.md) before any restart, handoff test or new capture. Owner reports unavailable boost throughout the roughly9 a.m. ride (15 minutes each way) and intermittent disappearance of our performance row; factory speed stayed visible. Preserve evidence from a faulted/stopped worker too. No incident logs have been collected yet. MOST still precedes the separate gear diagnostic after this read-only preservation step.

This preparation started at clean `v2-ux` `62dbc4c4217e1262140681833c43f104e4f412a5`. No vehicle connection, interface capture, deployment, startup edit, service restart, coding or firmware operation occurred. Installed repaired V2.1, exact V2 rollback, V4 and original inputs are unchanged. V3 activation/licensing remains paused; this is observation preparation only.

## Task 1 — MOST connection/startup capture

Required original traffic: **veom0, `host 160.48.199.253 and tcp port 5555`**, beginning with the natural connection opening and continuing through the observed startup/service-registration exchange. Capture this before introducing any DME gear diagnostic traffic.

### Manual runner repair completed

`tools/most_manual_capture/run_most_capture.py` now requires the exact **repaired V2.1 manifest**, SHA-256 `2d9812d9e21e9a5f987481ce566b9ada19c02343df791eb8e79a9b48d5af7d2b`, before creating any SSH client. It derives and verifies all15 installed component/configuration identities, including resident `c7f671c4…` and worker `7001ed54…`. Older V2 and faulty first-V2.1 kits are rejected; checks were expanded rather than disabled.

- Run identification uses shell `echo` with fixed text, a validated32-hex nonce and shell PID, followed by same-process `exec`. `echo` is present in the original successful repaired-V2.1 command journals. Failure to emit the marker prevents execution. Exact marker, SSH outcome and recorder summary remain separate checks. Exit7, for example, establishes failed-process completion, not a successful recording; exit255, signals, missing/wrong/extra marker output or SSH timeout do not establish completion.
- File existence uses distinct exit statuses; transport errors, symlinks and unexpected file types are rejected. Binary retrieval still uses the target's demonstrated `cat`, twice for capture files. Changed retrievals preserve the original plus the changed bytes rather than overwriting evidence.
- Cleanup requires known completion, recorded health, exact nonce ownership, recorder hash, stable local/remote evidence hashes, nonsymlink files and an exact directory inventory. It removes only enumerated files, checks the directory is empty, then uses the previously demonstrated QNX `rm -r` on that exact directory and verifies absence. No wildcards, process searches/signals or parent-directory removal. An unexpected file prevents directory removal; unknown or failed cleanup is not reported as success.
- The retained19 November `most-baseline/cleanup-followup.json` records the exact-directory `rm -r` command returning0 with an absence check. This is actual target evidence, separate from this turn's real-host-shell tests. The imported legacy `run_v1_validation.py` is not the capture entry point; only its existing verified-SSH `Remote` class is reused.

The target recorder was **not rebuilt**. Its previously executed corrected ELF remains SHA-256 `b771824d8cf48677dfd97351877de17e15b878621570ec71da5a175f7e1d1c8c`; source `134e3ec3…`. The refreshed private kit passes23 test groups:11 new runner controls,9 capture-fidelity controls and3 existing build/provenance controls. Initial repo-only testing passed the runner/inspector controls but failed three build controls because private reference inputs were absent; that failed log is preserved. Restoring those inputs into a new private kit resolves the tests without weakening them or rebuilding anything.

This runner remains a **15-second manual qualification/current-traffic pilot**, with512KiB combined cap,8MiB reserve and256KiB additional headroom. Its default prints an offline plan. A later-starting pilot cannot meet the startup objective.

### Early-start decision and exact unapplied draft

Reused [native early-capture evidence](V3-EARLY-CAPTURE-2026-12-03.md), including the recovered starter plugin and original dependency fixtures. The4 December read-only bundle supplies a new installed-byte comparison:

| Retained installed file | SHA-256 / implication |
|---|---|
| `/opt/sys/bin/starter` | `dc6bac6dd079bc414fb278c03b27b025f2537c16d32d1bca7408caf12f465d4a`; identical to the tested native starter. |
| `/opt/sys/bin/most` | `b114af0fed2a02a89245c133b79f68e0df0120084b5b67ab1fb4abba444af511`; identical to the traced connection implementation. |
| `/opt/sys/etc/starter.cfg` | `813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c`; original V1-preserving startup bytes remain the installed V2/V2.1 configuration. |

Native dependency tests were rerun using that **captured installed starter**. They pass21 admission combinations,12 interface transitions,6 launch cases,2 pathspace cases, the monotonic timer,2 integrated expiry/launch cases and the package control. OS clocks/stat/thread boundaries and inert process-launch boundaries remain disclosed models, not a QNX boot. Eleven existing real-host process/readiness/failure rehearsals also pass. The loaded plugin's exact runtime path/bytes were not resolved by the read-only bundle; do not elevate the boot-image plugin match to a loaded-binary match.

The selected draft keeps every original MOST executable name `/opt/sys/bin/most`. An independent one-shot recorder publishes readiness only after capture/filter/output initialization and a nonce/PID-verified pipe acknowledgment. Original hard dependencies52/36 and timed20 remain intact. New timed readiness71 is500ms with50ms polling; timeout permits the native admission predicate to proceed without recorder success, and RUN ignores readiness loss in the tested paths. This is a **logical event-loop timeout, not a hard500ms wall-clock guarantee or complete factory-startup preservation proof**. The recorder's own readiness wait is2s, so the draft explicitly permits MOST to launch before successful recording; only actual readiness/opening evidence could qualify a capture.

The exact draft was regenerated from the4 December retained installed configuration. New identifiers remain interfaces71–73, processes124–126 and package80, checked against the full configuration. Unrelated entries, MOST arguments/environment/priority/partition and existing dependencies are preserved. Private `startup-review/` contains:

- `candidate-UNAPPLIED.cfg`: SHA-256 `0036bc4551eff63abd866806e2168f2760f4c5dbbe2bd5fa18174c9947e83fba`.
- `configuration.diff`, complete inventory/manifest and `baseline-v1.cfg` (historical filename; these are the unchanged installed startup bytes).
- `restored-check.cfg`: byte-identical to the original, SHA-256 `813ee236…`. Restore rejects an unexpected candidate or baseline and refuses to overwrite an output.

It proposes two separate executables under `/opt/hmi/bin/`, output `/fs/ram5/supra-v3-socketipc.*`, and one-shot token `/var/opt/sys/supra-v3-capture.armed`. Executable placement is separate from RAM storage. The independent service never starts or signals MOST. Child exit/crash, missing readiness and its own242/245-second research ceilings are covered by existing host controls, not target execution. The changed startup file, both binaries, token and consumed marker would persist until explicitly restored/removed. Consuming the token does **not** restore startup or remove the extra timed dependency.

**Do not deploy this draft. Remaining requirements before a startup attempt:**

1. Verify actual QNX `name_attach` publication at the starter's `/proc/mount/dev/name/local/…` metadata path, and removal on exit/crash. Host pipes and modeled `stat64` do not establish this. It requires an appropriate isolated QNX runtime or a separately reviewed bounded target qualification; neither was run here.
2. Establish the applicable whole-boot/package supervision allowance and exact loaded plugin context. The native dependency timeout alone does not prove that an extra wait cannot trigger a different supervisor. The retained evidence provides no complete boot deadline/ordering proof.
3. Qualify the recorder-ready → MOST-connect timeline and a registration observation window. No original opening/last-startup-registration timestamps exist. The traced1-second transport retry does not establish a naturally occurring reconnect. **No startup duration is approved**: the old240-second limit is a research ceiling, not a measured requirement;15seconds is only the manual pilot. Do not invent a window from steady-state packet rate or other services' startup times.
4. Set and verify a storage budget against actual RAM5 headroom. The fresh retained `df` reports **14,679,040 bytes total,9,871,360 free**, not28MiB. The old early draft's4MiB cap +8MiB reserve +256KiB headroom needs12,845,056 free bytes and fails that conservative admission. Only1,220,608 bytes remain after reserve/headroom in that snapshot. The recorder's reserve checks would stop early rather than guarantee a full window. The service currently passes default limits; a smaller reviewed budget must be explicitly passed and tested before use. A current free-space snapshot and boot growth allowance are still required.
5. Review and separately authorize the final exact startup diff, placement and recovery transaction. Prior RAM-only capture authorization does not authorize startup edits. No live startup installer or restart command is supplied by this preparation.

### Evidence handling and future authorized order

Once those prerequisites are satisfied: obtain a new timestamped private evidence directory and verify the repaired15-file identity, activation/fault/worker state, advancing RPM/heartbeat and free space using the established parked workflow. Preserve exact current startup bytes and hashes; reject any mismatch. Confirm parked/normal displays and closed factory popups. Stage only the separately reviewed independent capture arrangement; then use the planned ordinary startup, with no forced service reconnect or gear queries.

Readiness must identify the run nonce, child PID and monotonic time after capture initialization. Retain original PCAP, sidecar, independent launch/completion evidence, exact executable/source identities and all failures. Missing summary, early budget/reserve stop, drops, truncated bytes, uncertain process completion or readiness arriving after connection opening means incomplete coverage. Do not convert a later successful decoder result into a complete-startup claim.

Reuse `tools/v3_most_20261203/decode_capture.py` with `--category original_capture`, the original PCAP and matching sidecar, writing a **new** output. It preserves packet offsets/hashes, directional connection generations, timestamps, retransmissions/conflicts and gaps; refuses alignment without SYN and refuses decoding across loss. TCP packet boundaries, PSH, plausible lengths and plausible A01 headers are not boundary witnesses. Keep original captured records separate from historical re-encodings and synthetic tests. Inspect the actual opening handshake and its generation; directional SYN presence alone is not a claim that the complete three-way handshake was verified.

Report three separate answers: **connection opening captured? original framed registry records usable and what finite lifecycle coverage? any81/82 graphics registration, with what source/receiver correlation?** A complete individual A01 record is not proof that every transient startup registration was seen. A registered graphics FBlock alone is not a proven Supra drawing adapter or full-area HUD capability.

Retrieve files twice, verify stable bytes and local SHA-256/manifest, preserve original outcomes, then perform exact-owned cleanup only after independently established termination. Restore any authorized startup change byte-for-byte and verify the original hash. Remove only experiment-owned executables/tokens after verified retrieval; leave installed V2.1 untouched. Verify repaired V2.1 health/progression and normal displays. Preserve original evidence privately to Drive and sanitized results to Git. Capture failures remain retained, not relabeled or cleared.

This turn's reanalysis of the original35-packet capture again finds two directions, no SYN, no observed sequence gaps/conflicting overlaps and **zero admitted decoded records**. No startup registry or provider absence can be inferred. All13 existing decoder/capture tests pass unchanged. No new capture occurred.

## Task 2 — separate DME manual-gear diagnostic

Perform only **after** task1's capture is finished, evidence retrieved and any authorized startup experiment restored/checked. If MOST qualification is still pending before the visit, say so before a restart; do not silently substitute a pilot. A gear-only session can be explicitly deferred/separated without declaring MOST complete.

Use the prepared [DME lever-sensor diagnostic](V2-1-GEAR-DIAGNOSTIC-2026-12-04.md), not the already rejected Vehicle228 or C0/05/D09 candidate. DME12 read **22 59 40**, `GbxPos_numLvrPos`, is a source-backed candidate; it has no original Supra reply yet. Existing fixed reads pin F101 identity and retain F197/4150/5881 context. No sweep, session change, unlock, write, adaptation or reset.

Use the already verified connection. Ordinary navigation yield can pause competing V2.1 pressure reads **now, after MOST recording**. While parked, record actual cluster indication and held neutral, reverse and first;10 samples per held label within the collector's20-second limit. If unsupported, malformed or unchanged, stop this candidate rather than asking for all gears again. If distinct values match the candidate definition, separately record2–6 and return to neutral. No movement or speed/RPM inference is required. Preserve raw bytes and timestamps even if the mapping fails.

`tools/manual_gear_diagnostics.py` defaults offline; its exact fixed diagnostic command is in the linked report. Do not enable the candidate mapping or replace the installed worker based only on this definition. End guidance and verify V2.1 return, RPM/heartbeat progression and both normal displays. Save gear evidence in a separate directory/manifest and report separately from MOST. Neither result alone demonstrates full408×132 activation.

## Private review kit

New evidence root: `outputs/most-next-session-20261204/`. It contains refreshed `manual-kit/`, exact repaired manifest, startup review/rollback, installed-byte comparison, native/current-starter results, failed and passing test logs, original35-packet reanalysis, separate offline gear/manual plans and a machine-readable decision with `startup_qualified: false`. No target component or startup file was rebuilt or changed. Use the verified recovery receipt for transport/restoration of this **local review kit**, not installation.
