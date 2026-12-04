# V2 upgrade from the current V1

Current release: [4 December preparation](V2-INSTALL-READY-2026-12-04.md), private kit `outputs/v2-install-ready-2026-12-04/release`. Use its worker, controller and [standalone instructions](V2-INSTALL-KIT-README.md). It includes immediate-ON flashing shift onset, read-only preflight and an explicitly disabled unverified manual-car gear map. Earlier kits/results below remain historical evidence.

The continuous V2 candidate uses V1's resident supervisor, startup gates, pre-send hook, acknowledged-idle admission and recovery rules. It presents the 230×36 wave tach with RPM, PSI and factory HP/TQ. It yields before factory radio/navigation activity and starts a new worker after both factory lanes commit idle. The individual bounded worker used during the 2 December radio trial intentionally exited; it could not provide this automatic return by itself.

V1 and receiver firmware have not been changed by this offline preparation. This is a staged installation candidate, not a claim that the persistent V2 upgrade has already passed on-car acceptance. The earlier first-session V1 restoration was verified. After the later radio trial the owner left; a second V1 restoration was not independently verified.

The subsequent [offline hardening pass](V2-HARDENING-2026-12-02.md) fixes commit-time health races and activation-backup durability checks. The 3 December worker additionally gates unverified gear. The 4 December build includes the shift-phase correction in the shared rendering object, so both executable hashes change although the supervisor source is unchanged. Both current artifacts were rebuilt and audited.

## Implemented and verified offline

- Separate `SUPRA_V2_RESIDENT` build selects continuous combined V2; the normal resident build still selects V1. V2 continuous mode requires supervisor broker and heartbeat paths.
- Six alternating radio/navigation takeover and return cycles run the actual host-built resident and worker against loopback protocol peers. Seven workers start, removal precedes CLEAN, and pending/unacknowledged idle commits never grant drawing. Pressure timeout keeps RPM running; uncertain removal quarantines instead of restarting.
- Each restart archives both drawing and pressure journals. A leftover pressure journal originally prevented the second worker from starting; the regression now covers that failure. Pressure logging is bounded to approximately 1 MiB, alongside the existing drawing-log bound.
- Existing V1 resident regressions pass, including native-input retry, delayed replies, startup deadlines, factory-slot coexistence, transport closure and fault retention.
- Both QNX ARM binaries build with warnings as errors and pass the captured-runtime dependency/import audit. Host protocol tests are not execution of these QNX binaries on the head unit.
- Upgrade tests inject interruption at each switching operation, then restore the exact V1 pair. Unknown installed or staged bytes are rejected. Existing fault markers are never removed. Activation is inhibited while the two binaries are replaced and checked.

The private package is `outputs/v2-persistent-upgrade-2026-12-02`. Its rollback supervisor is the **current repaired V1** (`78d463e6…`), not the original 18 November supervisor. The manifest verifies all 15 current-V1 captures and the two V2 replacements. Startup wrappers, preload library, profile and factory configuration bytes stay pinned. No native settings plugin or receiver firmware is included.

## Receiver008 replay of this worker

The actual host-built worker, using synthetic acquisition/monitor boundaries and a byte-preserving external relay, passed 346 acknowledged transactions in unchanged receiver008. Steady and flashing trials each acquired 49 samples at 100 ms median / 200 ms maximum gaps. Stale HP/TQ withdrew only their 408-pixel region; the single flashing light changed 98 pixels. All six HUD/cluster cleanup comparisons returned zero differing pixels. All seven receiver-image hashes remained unchanged. Evidence: `outputs/v2-upgrade-receiver-2026-12-02/worker-analysis.json`.

This replay proves rendering and clearing; the six takeover/return cycles are the separate actual-resident loopback integration test. The QNX ARM binaries were built and statically audited, not executed by this receiver emulator.

## Remaining limitations

Gear property 0x228 returned raw zero in the parked manual-car tests. The current worker explicitly keeps every raw value unavailable/dashes until its mapping is demonstrated. HP/TQ are the factory sport display values, not independently calibrated dynamometer readings. Moving pressure was observed in the car, but this is not an independent boost calibration. The default shift indicator is steady. The file-backed steady/flash preference works; native iDrive settings page loading/focus still needs its separate validation and is not part of this installation.

Persistent cold-start, cable-free operation, sustained live pressure acquisition, radio/navigation automatic return and endurance must be accepted on the actual car. The emulator and host tests reduce that remaining session to specific acceptance checks; they cannot establish those physical results.

## Reproduce the package

From the repository root, build with the configured QNX SDK:

```sh
sh environment/build-v2-upgrade.sh
sh environment/test-v2-resident-offline.sh /private/supra-profile.bin /private/new-resident-test
python3 tests/test_v2_upgrade.py
python3 tools/prepare_v2_upgrade.py \
  --old-kit /private/v1-accepted-kit \
  --current-resident /private/current-supra-resident-qnx \
  --resident build/supra-v2-resident-qnx \
  --worker build/supra-v2-sport-worker-qnx \
  --runtime /private/captured-runtime \
  --output /private/new-v2-upgrade-kit
```

The package builder refuses wrong V1 bytes or failed target audits. Do not use `persistent_install.py` for this existing installation: that tool is for a fresh install.

## Exact next parked-car session

Use the reference Supra, known normal displays, closed navigation/radio popups and an authenticated, host-verified ENET SSH master. First collect current V1 health and establish the last trial has cleared. Do not deploy while driving. No remote restart is performed by this runner.

Set `KIT`, `EVIDENCE` and `SOCKET` to the prepared private kit, a new local evidence directory and the verified SSH control socket. From the repository root, each command is a separate reviewed phase:

```sh
python3 tools/v2_upgrade.py preflight --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py stage --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py freeze --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py switch --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py arm --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

`preflight` verifies current V1 hashes and fresh machine health without target writes; visual state is checked separately. `stage` repeats preflight before staging verified old/new pairs. `freeze` requires cooperative CLEAN and terminal cleanup proof before writing its own inhibition marker. `switch` archives activation tokens, replaces only the two executables and verifies every pinned file while inhibited. `arm` permits one boot; it does not enable all future boots. An interrupted switch remains inhibited; retain evidence and use rollback rather than bypassing a failed check. The release is on the existing `/var` data filesystem; the runner makes no `/opt` writes or remounts. A write failure stops the phase.

Perform the usual normal iDrive restart, reconnect the verified SSH master, and verify:

1. V2 starts once factory admission is established. RPM, HP/TQ and PSI refresh, with unavailable gear shown honestly. No clipping/flicker or factory-display changes.
2. Open the radio-selection popup. V2 clears before the popup; the popup responds normally. Close it and verify V2 returns automatically.
3. Start and end ordinary navigation guidance. Confirm the same priority and automatic return; no need to operate or rev the engine to test this lifecycle.
4. Run the `observe` phase to save the current worker-start count and supervisor time. Leave that resumed V2 active for at least five uninterrupted minutes. Collect logs; check fresh samples, bounded journals, no fault/quarantine and advancing heartbeat.
5. Test both shift modes with the validated offline high-RPM fixtures; do not rev the parked car to reach the indicator threshold. A live low-RPM test cannot validate threshold visibility.

After both factory return tests, start the five-minute interval:

```sh
python3 tools/v2_upgrade.py observe --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

A later worker restart invalidates that interval; repeat the acceptance interval after resolving the cause. This uses supervisor monotonic time and worker identity rather than upload counts, because unchanged-image uploads are intentionally suppressed.

Collect evidence and, only after the observed startup, both returns and clear behavior pass, commit:

```sh
python3 tools/v2_upgrade.py collect --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py commit --execute --visual-acceptance-complete --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

Commit rechecks acceptance after the health-check interval and requires fresh, advancing RPM samples as well as the supervisor heartbeat. It additionally requires the consumed trial, matching bytes, no inhibition, active worker, advancing heartbeat, both lanes' active/idle commits, at least three worker starts/two clean stops, five minutes of supervisor uptime and a five-minute increase since `observe` with the same worker-start count. It then enables future boots and leaves the accepted app running. Follow with one ordinary restart and read-only `verify-v2`, plus owner confirmation of visible operation, to verify persistence; extended cold-start/drive endurance remains separately recorded.

To select the persistent file-backed preference, use the same runner's `preference` phase with `--shift-mode steady` or `--shift-mode flash`. This is a maintenance setting, not a claim that the native iDrive settings page is installed.

## Cleanup and exact V1 rollback

While a healthy trial runs, `freeze` requests CLEAN and records terminal cleanup, then inhibits further starts. Verify visually that V2 is gone. Run:

```sh
python3 tools/v2_upgrade.py freeze --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py rollback --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

If switching already failed while inhibited, skip `freeze` and run rollback after inspecting the saved commands. Rollback accepts only the known old/new binary pair, restores exact current V1, verifies every pinned file, restores the saved enable token and removes only this transaction's inhibition marker. It does not delete fault records, uninstall the hook or erase evidence. A fault marker or uncertain cleanup requires inspection; it is deliberately not auto-cleared. Restart normally, verify V1 visible/updating and both displays normal, and use read-only `verify-v1` to recapture the 15 hashes and advancing heartbeat/RPM before calling restoration complete.
