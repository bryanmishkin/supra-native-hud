# Audited one-trip HUD batch — 30 November 2026

> **Current readiness override (30 November):** Read [the next-car readiness addendum](NEXT-CAR-PASS-READINESS-ADDENDUM-2026-11-30.md) first. The next pass starts with read-only baseline capture. The display commands below are retained preparation, not authorization to execute; V2 and factory TestBmp experiments remain gated as specified in the addendum. D031 is pending, with no archived positive or negative reply.

This is the current entry point. Run only from the package's `source/` directory. Historical runners under `evidence/` are evidence, not alternate instructions. No firmware build, V2 kit, compiler, Unicorn or Internet connection is needed at the car; the live tools use Python3 standard libraries and the existing verified SSH master. Research reproduction separately requires Unicorn and the private pinned firmware inputs included in the evidence archive.

## Scope and decisions

| Research route | Trip disposition | Why |
|---|---|---|
| A102 solid408×132 TestBmp node | Run RGB first | Tests external activation and projected height |
| A102 named factory asset on that node | Run grid after clean RGB; skip if RGB already proves strip-only output | Tests bitmap path independently of solid brush |
| Exact0x5d measurement asset | Run after taller RGB/grid and clean removal | Identifies missing outer rows/columns and center alignment |
| Custom408×132 marker and RLE/cache pipeline | Included for offline continuation; no live upload/binding command | Numeric uploaded cache has no proven external binding to TestBmp |
| Built-in480×240 imgviewHUD | Evidence included; no live command | External command transport and inverse not established |
| PiP277×160 HUD destination | Evidence included; no repeated producer test | External sink activation not proven; earlier output was cluster-only |
| List/table/Carousel and corrected columns | Evidence included; no repeat menu test | Known targets do not establish a contiguous larger surface |
| Resolution, height adjustment, strip/tail and Hz | Closed for this trip | Prior results/receiver code do not justify repeating them |

Three distinct cases are prepared, not three guaranteed executions. Any rejected/uncleared test stops the batch. No guessed fallback, firmware patch, unlock, coding or extra pattern sequence follows failure. Compatibility of the analyzed004 firmware behavior with installed008 is the live question. This is all currently evidence-supported larger-surface testing; arbitrary uploaded graphics are not yet ready.

## Before leaving

Have the full extracted package locally, with `source/`, `references/`, `evidence/`, `OBSERVATIONS.json`, `MANIFEST.json` and `START-HERE.txt`. Check the package inventory with the supplied verifier. Keep power and sufficient local space for photos and journals. Run:

```sh
python3 verify-package.py
cd source
python3 tools/hud_trip_v1.py capture
python3 tools/run_hud_diagnostic_surface.py
python3 tools/verify_current_v1_test_baseline.py --read-plan
```

These commands do not contact the car. The archive includes all26 exact factory references, the custom marker, prior photos/captures retained in the earlier kit, native-check reports, expanded offline research and the current source tree. `AUDIT.json` records inventory and validation. Reference images are for visual comparison; they are not files the runner uploads.

## One parked session

Park outdoors with engine running and keep ignition stable throughout each start/stop pair. Stop navigation and close the radio selector. Use the already authorized ENET access and verified SSH master. Determine current addresses/interface; never reuse stale connection values blindly. Set `SESSION` to a new local directory, `HEAD_IP`, `SSH_MASTER`, `GATEWAY`, `SOURCE_IP` and `ENET_INTERFACE` to verified current values.

1. Photograph V1 and the normal HUD speed text in one fixed framing if V1 is running. Record actual current status; its historical pause does not prove it remains paused after ten days. Capture all15 installed files and runtime/fault evidence:

```sh
python3 tools/hud_trip_v1.py capture --execute --head "$HEAD_IP" \
  --ssh-socket "$SSH_MASTER" --output "$SESSION/pre"
python3 tools/hud_trip_v1.py pause --execute --head "$HEAD_IP" \
  --ssh-socket "$SSH_MASTER" --output "$SESSION/pause" --factory-overlays-closed
```

The pause helper checks the current corrected V1 hashes, enabled state, filesystem protection and factory hooks, then calls only the existing supervisor's cooperative stop. It handles an already STOPPED worker without another stop. It stages nothing and edits no installed files or activation tokens. A failed check ends admission; do not bypass it. Confirm both displays normal before drawing. The older V2 preflight expects the18 November supervisor and is not appropriate here.

2. Run RGB. The diagnostic runner independently checks V1 STOPPED, pinned ECU identity and the exact stop acknowledgement before start. Watch only when it prints WATCH NOW. Capture height relative to the original footprint and speed text, with separate observations for windshield and cluster.

```sh
python3 tools/run_hud_diagnostic_surface.py --execute --case rgb \
  --gateway "$GATEWAY" --source-ip "$SOURCE_IP" --interface "$ENET_INTERFACE" \
  --head "$HEAD_IP" --ssh-socket "$SSH_MASTER" --v1-pre "$SESSION/pause/files" \
  --stationary-v1-paused --output "$SESSION/rgb"
```

3. Require stop acknowledgement AND visually clear displays. If start was rejected, cleanup uncertain, or the result is only the familiar strip, stop the batch. If accepted and clean, run grid to test the distinct bitmap branch (an absent solid result should be recorded, not called taller):

```sh
python3 tools/run_hud_diagnostic_surface.py --execute --case grid \
  --gateway "$GATEWAY" --source-ip "$SOURCE_IP" --interface "$ENET_INTERFACE" \
  --head "$HEAD_IP" --ssh-socket "$SSH_MASTER" --v1-pre "$SESSION/pause/files" \
  --stationary-v1-paused --output "$SESSION/grid"
```

4. Only after genuinely taller RGB/grid results and both cleanups, run the measurement case. Compare to `references/0x5d_m15_measure_1_5x13.png`, including outer rows, side markers and center cross. Keep the same camera framing. A cluster-only result is not windshield success.

```sh
python3 tools/run_hud_diagnostic_surface.py --execute --case measure \
  --gateway "$GATEWAY" --source-ip "$SOURCE_IP" --interface "$ENET_INTERFACE" \
  --head "$HEAD_IP" --ssh-socket "$SSH_MASTER" --v1-pre "$SESSION/pause/files" \
  --stationary-v1-paused --output "$SESSION/measure"
```

Each case lasts30seconds and attempts stop on completion or interruption, including loss of the start reply. No ECU timeout is proven. Both start and stop depend on operating state; keep ignition and connection stable. On missing stop ACK use only the prepared inverse, retaining every log:

```sh
python3 tools/run_hud_diagnostic_surface.py --execute --cleanup-only \
  --gateway "$GATEWAY" --source-ip "$SOURCE_IP" --interface "$ENET_INTERFACE" \
  --output "$SESSION/cleanup-retry-1"
```

Never infer removal from process exit or unplugging. Do not start a next case with uncertain removal. An extra cleanup attempt requires a new output directory. Visual gates are operator-enforced; the runner cannot see the displays.

5. With displays clear, collect before any owner restart and compare all15 files:

```sh
python3 tools/hud_trip_v1.py capture --execute --head "$HEAD_IP" \
  --ssh-socket "$SSH_MASTER" --output "$SESSION/post"
python3 tools/verify_current_v1_test_baseline.py --pre "$SESSION/pre/files" --post "$SESSION/post/files"
```

6. Resume V1 through the established normal owner-operated iDrive restart unless the owner again explicitly defers restoration. Re-establish the verified SSH master after restart, confirm V1 visibly updating, then:

```sh
python3 tools/hud_trip_v1.py verify-return --execute --head "$HEAD_IP" \
  --ssh-socket "$SSH_MASTER" --output "$SESSION/return" --v1-visible
python3 tools/verify_current_v1_test_baseline.py --pre "$SESSION/pre/files" --post "$SESSION/return/files"
```

This checks actual RPM/frame and heartbeat progress, hashes, hooks and healthy worker state. File preservation alone is not runtime restoration. Retain journals, raw diagnostic frames, pre/post captures, faults, photos and completed observations before unplugging. Save to GitHub/Drive after the session without putting private captures in Git.

## Audit result

The earlier package retained the main evidence but nested several older kits and omitted direct access to portions of the offline investigation. This recut flattens retained archive evidence, adds the offline research directories and pinned inputs needed for the new native verifiers, supplies exact references at top level, fixes the broken third-row table, and replaces the stale V2 preflight dependency. No new drawing command or installed V1 change was needed. See `AUDIT.json` and `MANIFEST.json` for the precise included-file inventory; this is not a claim that every firmware distribution downloaded during research is required at the car.
