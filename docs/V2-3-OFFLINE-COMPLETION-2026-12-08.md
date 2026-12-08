# V2.3 persistence and fault recovery — offline completion, 8 December 2026

**Later completed vehicle correction:** [permanent enable and one normal restart are now verified](V2-3-PERMANENT-2026-12-08.md). The preparation/trial statements below describe their earlier checkpoints. No reinstall was required, and the completed car session is disconnected.

The owner's current direction is **away from the car, finish offline**. No vehicle connection, deployment, enable-token write, restart or installed-file change occurred in this follow-up. V4 and the unrelated untracked menu research are unchanged.

## What prevented the HUD returning

The [car trial](V2-3-CAR-TRIAL-2026-12-08.md) left V2.3 programs and menus installed but did not save permanent activation. The consumed one-boot token cannot activate a subsequent boot. The missing enable token explains the known state; a fresh target inspection is still required to rule out a different current failure. The agent's unfinished acceptance step was not a successful permanent installation.

The [narrow recovery](V2-3-PERSISTENCE-RECOVERY-2026-12-08.md) now also has a `verify-running` phase. After the owner performs an ordinary restart, it reads exact installed/menu/rollback identities, enabled/fault state, healthy resident state and advancing RPM/heartbeat using the existing production health checks. It writes nothing and does not invoke the five-minute/radio-counter trial gate. Missing/stale samples, changing worker identity, unavailable ownership or quarantine fail the check. It reports physical restart, visual output and road endurance separately rather than inferring them from health.

No production resident, worker, menu, boot gate or commit-helper change was needed for this persistence correction. Those exact installed artifacts are preserved. Sixty retained source/build inputs under `src`, `tools` and `environment` match the frozen target-build source byte-for-byte; the original selected package and its broader 78-input/87-file audit remain the release evidence. The previously demonstrated native menu/receiver tests are reused, not claimed as a new emulator run here.

## Fresh-boot proof

`tests/test_v23_fresh_boot_persistence.py` compiles and executes the existing native commit-helper and both boot-gate sources on the Mac with only isolated paths/role substituted. The factory and supervisor are inert process stand-ins.

1. Exact consumed token, no enabled token, fresh RAM state: both real gates select the normal factory process without HUD activation and record `not-armed-or-enabled`.
2. The real native commit helper creates the exact mode0600 persistent token; the test does not handwrite it.
3. All experiment-owned supervisor/RAM state is discarded. Both gates activate on each of **two fresh host boots**, share one supervisor within a boot and preserve factory arguments. Neither boot has an armed or RAM trial token.
4. A later disabled marker still prevents activation. No persistence setting overrides fault inhibition.

Together with the recovery tests, 11 tests pass, including the actual native commit, unknown/partial-state preservation, lost-reply readback and real production health/progression methods against modeled files. This does not establish execution of those new boot sequences on QNX or the vehicle.

## What the new vehicle logs actually show

Original trial file `v23-car-session-20261208T140620Z/handoff-check/00003.stdout`, SHA-256 `0a05d220b05d84e7751c225580acaf0900a28f1e5fa21bc1c311be8f8053180b`, contains 6,188 complete JSON records. It records three pressure deadlines and one recovery, with no reported persistent-write errors. The first failed pressure read received only an acknowledgement; the next two recorded no header. A gear read failed in the same interval. A fresh complete pressure pair returned 922ms after the previous complete pair. This is an application log, **not an original diagnostic TCP capture**; attribution to engine state, SSH access or another cause is not established.

The pre-upgrade V2.2 retained trip3 separately contains 69 pressure `connect completion` failures (errno261) and 19 worker-exit events. Eighteen exit results are truncated/unparseable; one complete result reports `admission_denied`. Trip1's five and trip2's two exit results are also incomplete. These original logs cannot establish every earlier row-disappearance reason. V2.3 already includes the exit-result/tail retention correction and bounded retry/logging changes; the user does not need another binary replacement to obtain them.

## Tests against the selected V2.3 worker

`tests/v23_dec08_outage.py` runs the real retained V2.3 host worker against loopback transports. It models the observed ACK-only → three pressure deadlines → recovery sequence, with explicitly simulated changing RPM and a neutral-to-first gear transition after recovery. Keeping gear unavailable throughout the modeled outage is an additional control, not recovered wire evidence. The real pressure reader, logging, freshness handling, frame renderer, resource upload and selection/cleanup paths execute. The loopback receiver decodes the uploaded 230×36 pixels; this test is not native receiver scanout or a QNX performance measurement.

| Layout | Pressure failures / recovery | Largest RPM sample gap | Largest selection-request gap | Changing selected frames during outage | Cleanup |
| --- | --- | --- | --- | --- | --- |
| Wave | 3 / 1 | 56ms | 61.3ms | 14 | Passed |
| Converge | 3 / 1 | 58ms | 61.6ms | 16 | Passed |
| Orbit | 3 / 1 | 57ms | 60.7ms | 15 | Passed |

All three retain numeric boost only while the original pair remains fresh, show unavailable data after expiry, then recover boost and gear without stopping the worker. The tach continues to change and no selection withdrawal occurs during the fault. All owned resources are released on final withdrawal. All output JSON/retained trip records pass duplicate-key and completeness checks. The 300ms freshness limit is not extended to conceal outages.

The existing prolonged-outage control was also run against this V2.3 worker: after a 12-second refused connection, boost/gear recover in377.5ms after availability; after a12-second silent connection, they recover in546.8ms. Both runs complete and release all resources. These are deliberate host faults, not proof that the physical intermittent condition is eliminated.

The initial new test failed because its **observer** rejected the legitimate zero-resource selection used for final withdrawal. The observer was corrected to record withdrawal separately; the production worker was unchanged. `outage-a` preserves the failed cleanup result and journals; `outage-b` is the passing three-layout run. No failed attempt was relabeled as a pass.

## Ready correction and remaining car action

`tools/prepare_v23_persistence_recovery.py` produces a self-contained private host kit using the exact selected V2.3 manifests, every candidate/rollback file, pinned verification contracts and recovery dependencies. It refuses an unexpected baseline or an existing output directory. The kit's three phases default to offline plans; execution requires an already verified SSH master and a fresh evidence directory. It contains no automatic reconnect, restart, reinstallation or fault-clearing action.

The shortest next authorized parked session is:

1. Inspect the dormant state and exact installed V2.3/menu/rollback identities.
2. Save and read back the existing native permanent-enable setting, accepting the owner's recorded trial as explicitly documented. Do not fabricate the missing machine radio acknowledgement.
3. The owner performs one normal iDrive restart, then confirms visible updating output. With factory popups/guidance closed, run the short read-only `verify-running` check.

No repeated five-minute trial or menu reinstall is part of this correction. If fresh state differs, preserve that specific result. Road testing remains necessary to assess intermittent real-world boost/gear behavior. Permanent activation is **prepared, not applied**, and the car is not claimed ready merely because this offline work passed.

Private evidence and the portable kit are in `outputs/v23-offline-completion-20261208/`. The frozen V2.3 release, V2.2 rollback and previous verified car archives remain unchanged.

## Verified recovery

Engineering commit `c3ecbe9d0e56ac6d5fd155e25b1adcea2a2002be` is pushed and matched against remote `v2-ux`. The [private recovery archive](https://drive.google.com/file/d/1LdhsMlLTLpFQb4CVLs3K3aA4k4578ut5/view?usp=drivesdk) is1,199,001 bytes, SHA-256 `9f668e8526cde9fbe37da52c5a13aeaf7c50530d69436e92ca6ea0258db7347d`. It preserves659 logical files/236 unique payloads: portable kit, current and failed test evidence, original input logs, selected host worker/frozen runtime source, changed engineering files and a verified incremental Git bundle from1a63c4b. Owner-only permissions, size/MD5 and a complete downloaded readback passed, including ZIP CRC and every payload hash. This later receipt is outside the immutable archive.

The portable kit's43 payloads all passed checksum verification. Each of its three phases ran as an offline plan from an unrelated working directory; missing connection, unexpected manifest and attempted output overwrite were refused. Eleven focused persistence tests and three existing package/transaction controls passed. Original target artifacts remain unchanged and permanent activation remains unapplied.
