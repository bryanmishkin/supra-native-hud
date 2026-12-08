# Next car session: bounded RPM/shift timing comparison

**Completed on 8 December 2026; do not rerun automatically.** See the [vehicle results and restoration](HUD-RPM-CAR-2026-12-08.md). The following preserves the original offline procedure. Use the currently installed public 2.0/internal V2.3 identity. The purpose is to measure the fast candidate on the head unit, not install an upgrade or certify unknown engine acquisition age.

## Before the session

Bring ENET and, if available, a phone that can record the HUD at 240 fps. Park before connecting. Keep iDrive running until the surviving logs have been copied. A stationary test uses a warmed engine, neutral and the normal parked-car workflow. No driving test or high-RPM run is needed for this comparison.

The private kit is `outputs/rpm-next-car-20261208/kit-final/`. Its generator, `tools/prepare_rpm_timing_session.py`, checks exact input hashes before copying, refuses an existing output directory and performs no connection. It contains:

- Exact released 2.0 worker `2c1a79453e2f95b54aae26ca9fcea8097a1d9b2e5f4d64946e9db218f1cfef48`.
- Experimental 10 ms worker `7d808539db22a3dd763ad7cf88b0f2ccc37f81772ccb4ae42ace5a942e6c9eaf`.
- Experimental 5 ms worker `26a3bb3262dbd7afea76ccb89f6e2c884a632e529906cd229c652c973bd703c6`.
- Exact private profile, isolated 1500 RPM/light-on/Wave/cyan preference files, case manifest and installed identity expectations. These preferences are passed only to temporary workers; saved menu preferences are not edited.

The target artifacts have prior QNX compilation/import checks and current host/native-receiver tests. They have not executed on the car. Their first target loader checks occur **before pausing the installed HUD**. A failed check ends the experiment while leaving it running.

## Session order

1. **Logs first.** Through a newly verified authorized connection, run the existing V2.3 kit's read-only `collect` phase before any stop/restart. Retain all surviving trip slots, current/previous worker journals, pressure/error records, faults and process/heartbeat state. Use the current collector; the old cold-start collector alone omits the later trip inventory.
2. **Verify the current installation.** Use `verify-candidate` with the exact current HUD kit and verify the installed menu. Compare all installed bytes, activation, preferences and startup snapshots. Record health/progression and actual storage/mounts. The private kit manifest is a retained baseline, not a fresh installed-file match. A new fault, identity mismatch or quarantine is a stop for evidence review, not permission to clear it.
3. **Stage only temporary experiment files.** Use a new, uniquely owned directory on the already qualified executable storage. Do not assume `/tmp` is executable: inspect the actual mount and run each candidate's existing `--self-check` and `--self-check-boost-diagnostics` before stopping the HUD. Copy/read back exact bytes; preserve command outcomes. Limit total experiment storage to 12 MiB with at least 8 MiB free reserve; reduce/stop if current storage cannot support that. No installed file or startup token is replaced.
4. **Pause released 2.0 once.** With factory popups/navigation closed and normal displays, use the installed resident's established `--stop /tmp/supra-hud-v1` command. Require `CLEAN`, final `STOPPED`, no remaining broker/handoff sockets and visible withdrawal. Preserve permanent `enabled` exactly. Do not use upgrade `freeze/switch/arm/activate` for this experiment.
5. **Run the following cases serially.** Each uses the actual existing worker option `--parked-v2-wide-combined-candidate`, exact profile and verified reference addresses/interface. The candidate's eight-second duration does not include initialization/cleanup; retain the existing bounded operation deadlines and a 30-second host command timeout. A host timeout is an unknown target outcome, not proof of termination.

| Case | RPM request setting | Shift mode | Drawing window |
| --- | --- | --- | --- |
| Same-build baseline | Released 100 ms | Steady |8 s|
| Moderate fast candidate | Response-paced 10 ms minimum | Steady |8 s|
| Fast candidate | Response-paced 5 ms minimum | Steady |8 s|
| First-flash check | Response-paced 5 ms minimum | Flash, starts ON |8 s|

The minimum poll interval is not an assertion of fresh source data at that rate. The experimental source-to-light target remains 25 ms p95 / 50 ms maximum; these short car windows are an initial comparison, not long-term tail qualification.

Start each run below the isolated 1500 RPM threshold. At the operator's cue, gently pass through that threshold and return below its release point while parked. Record the actual number of crossings; don't invent a large statistical sample from four short windows. Avoid changing saved menu settings during the experiment.

The manifest specifies each temporary preference environment. Unset inherited broker/heartbeat and shift-mode environment; set the real persistent disable-file guard. Use the canonical `/tmp/supra-hud-v1/active.jsonl` journal because the already-installed factory hooks use its direct handoff socket. Before each run, preserve/retrieve and move only the known inactive journal and its exact sidecars into the owned evidence directory. Never overwrite an existing journal or redirect the handoff arbitrarily. Preserve copied bytes and their hashes first.

The old `run_v2_validation.py` is pinned to V1 and is **not** the current 2.0 runner. Do not disable its identity checks. This kit is an operator-controlled case manifest using the verified direct-worker contract, not an unattended deployment program. Do not use `--probe-factory-rpm` as a fast source recorder: it prints only every 100 ms.

6. **Collect and gate each case.** Save stdout/stderr, exit status, worker journal, pressure/error sidecars, process completion and `cleanup_verified`/`shared_instance_preserved`. Require both displays normal and no owned image/control endpoint left before another run. Factory revocation, monitor loss, uncertain outcome/cleanup or input loss ends escalation. Analyze timing before advancing from 10 to 5 ms; receipt-to-selection-ACK over 50 ms also stops escalation. Never claim cleanup because the host command timed out.
7. **Restore and finish.** Retrieve/hash all records before exact-owned cleanup. Verify installed worker/resident/menu/startup/permanent enable and saved preferences still match the initial snapshot. The stopped resident is not automatically running again: the owner performs **one normal iDrive restart** after evidence retrieval, resuming the unchanged permanently enabled release. Verify advancing RPM/heartbeat, expected identity and normal displays; then disconnect. No reinstall, arming, persistence rewrite or five-minute test.

The four drawing windows total **32 seconds**. Access, collection, loader checks, cleanup and the final normal restart add time; do not promise a 32-second total visit. If an unexpected condition prevents the short workflow, preserve evidence and explain it rather than expanding the visit silently.

## What the measurements can establish

`tools/analyze_rpm_timing_session.py` analyzes the retained journal offline. It reports consumed receipt-time gaps and receipt-to-selection-ACK median/p95/max, counts samples above 50 ms, refuses negative/inconsistent durations and reports incomplete/malformed evidence. Reused timestamps are not counted as new source updates. It was tested against fault controls and a retained 643-selection fast-run journal.

These are **consumed** RPM samples, not a complete trace of every DSI callback. Neither that journal nor a 240 fps video alone supplies ECU acquisition time. Video shows first-flash behavior, relative visible timing and flicker; each 240 fps frame spans about 4.17 ms. Spoken marks identify a case but do not synchronize clocks to millisecond accuracy. A cluster numeral is another display, not an independent engine-time reference.

Therefore report separately:

- Target execution, consumed RPM cadence and receipt-to-ACK delay.
- Visible onset/first-flash observations and video timing uncertainty.
- Whether an independent source-time and clock-correlation reference was actually obtained. Without it, **engine-to-visible 25/50 ms remains unqualified**.

Faster rendering or fresh repeated values must not be presented as proof of fresher engine measurements. Keep the installed release as the normal build after this session; a permanent upgrade is a separate decision based on the measured results.
