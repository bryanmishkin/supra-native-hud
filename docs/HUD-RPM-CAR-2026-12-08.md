# Vehicle RPM timing comparison — 8 December 2026

Four temporary eight-second parked runs completed on the reference head unit. The 10 ms response-paced candidate reduced the 95th-percentile **consumed RPM receipt gap** from 101 ms to 15 ms. Receipt-to-selection-ACK p95 fell from 22 ms to 17 ms, with a 27 ms maximum. This establishes an improvement in the measured software path; ECU acquisition time and windshield scanout remain unknown.

The owner subsequently requested incorporating this improvement into V2. The next offline candidate selects **10 ms**, retaining most of the measured gain with a lower request rate than 5 ms. This is a patch candidate, not an update to the installed or published 2.0 release. [Next upgrade](NEXT-V2-RPM-UPGRADE.md).

## Original vehicle evidence

Logs were collected before pausing the HUD: current journals and pressure/error records, 19 surviving trip files, persistent fault records, startup PCAP and health state. The complete original outputs and hashes remain private. The surviving fault records include earlier factory-transport closure with proven cleanup; current preflight was healthy with advancing RPM/heartbeat, no live inhibition and the exact released files.

Public 2.0/internal 2.3, all 15 baseline identities, the production menu and saved settings were verified. Three exact-pinned workers passed their QNX loader and diagnostic self-checks before the resident was stopped. Tests used isolated 1500 RPM/light-on/Wave/cyan preferences, not saved menu files. Temporary binaries were placed in a uniquely owned directory on the existing writable application filesystem; RAM retained the configured 8 MiB reserve. Factory firmware, startup and installed executables were not replaced.

The released resident stopped once with `CLEAN`, final `STOPPED`, and absent broker/handoff endpoints. Four cases used the established direct-worker handoff path and canonical journal, serially. Each shell waited for its exact child and retained PID/exit evidence; child disappearance, owned endpoint removal, native cleanup and preservation of the shared graphics instance were verified before advancing.

| Case | Frames | Selected observations | Consumed receipt gap p95 / max | Receipt → selection ACK p95 / max | Observed raw upcrossings of 1500 RPM |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released 100 ms, steady |131|130|101 / 103 ms|22 / 39 ms|1|
| Fast 10 ms, steady |340|339|15 / 28 ms|17 / 27 ms|1|
| Fast 5 ms, steady |262|261|16 / 29 ms|16 / 26 ms|0 — idle only|
| Fast 5 ms, flash |416|415|18 / 24 ms|18 / 24 ms|2|

There were **1,145 selected-frame observations and zero recorded intervals over 50 ms**, including the conservative treatment below. Each case ended `duration_complete`, with `cleanup_verified=true`, `shared_instance_preserved=true`, no factory activity and no unknown monitor state. The raw upcrossing count is not a claim that every event was a distinct stable shift cue. Input variation differs between cases, so frame counts are not a controlled maximum-FPS benchmark. The owner did not watch the flash onset; it remains visually unverified. No additional engine test was performed to manufacture that observation.

## Retained logging failure

The strict analyzer rejected line 4590 of the 10 ms journal: `sample_ms=581846`, `ack_ms=581856`, but `source_to_ack_ms=11`. The tested source obtains ACK time and elapsed time using **two separate `now()` calls** within one `fprintf`; argument evaluation order is unspecified. Both original values and the analyzer failure are retained. No captured bytes or strict checks were edited.

For the session's disclosed continuation decision, both intervals were inspected and their conservative maximum used. The one discrepant record is 10/11 ms, and all 339 conservative maxima remain at or below 27 ms. Native completion and resource cleanup had already passed independently of that analysis failure. This was an evidence-logging defect, not a hidden negative duration or an excuse to disregard a >50 ms measurement. The next candidate reads the clock once; new journals must pass the unchanged strict analyzer.

## Restoration and scope

Every exact-owned staged file and journal was retrieved, hashed and verified before removal. Installed worker/resident, menu, startup and permanent enable remained byte-exact. The owner independently changed tach color from 3 (Green) to 5 (Violet) during the session and explicitly requested retaining the new color. All other snapshotted preferences matched; the experiment wrote no saved preferences.

The owner performed one normal iDrive restart. Released 2.0 returned visibly, both displays were normal, and read-only checks confirmed the expected hashes, advancing RPM/heartbeat and persistent enable. Experimental storage was absent and all session SSH connections/owned forwards were closed. No reinstall, startup-token rewrite, five-minute wait or firmware modification occurred.

These short windows do not establish long-term request-load safety, ECU source freshness, every-warning arbitration, physical first-flash timing or engine-to-visible 25 ms p95 / 50 ms maximum. Sample timestamps are head-unit receipts; the journal contains consumed samples, not every DSI callback. A transport acknowledgment is not a visible pixel. [Sanitized measured evidence](evidence/rpm-timing-car-20261208.json) preserves the per-case counts, hashes, discrepancy and limitations.

## Verified recovery checkpoint

Engineering commit `99e6e9964d30462846c5a5cc98f19d923f8f71ad` is pushed on `v2-ux`. Private archive `Supra-RPM-Car-and-V2-0-1-Candidate-20261208-Private.zip` contains the original session outputs and failed analyzer control, exact test inputs, candidate source/build/audits/tests, portable upgrade/rollback kit and incremental Git bundle. Size: 65,471,425 bytes; SHA-256: `2fe16c22180de476bf848ab1acb188c8553e2d0931ed5097009ccf7378fc2f6d`.

Drive metadata confirms owner-only access and matching size/checksums. Complete downloaded readback, ordered validated HTTP ranges, the full ZIP checksum and all 1,640 manifest-listed member hashes passed. The local proof is `outputs/rpm-car-v231-recovery-20261208/drive-readback.json`. This recovery note follows the archived engineering commit. `main`, V4 and the public2.0 tag remain unchanged; untracked menu research is preserved.
