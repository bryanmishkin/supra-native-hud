# Next Supra pass — parked read-only worksheet

This worksheet is for a future parked session after offline gates are reviewed. The 30 November baseline, D031 read, standard DME reads, and factory A102 RGB/grid/measurement tests are already complete; do not repeat the fixed A102 patterns. Keep the known-good V1 installation running. This worksheet does not authorize a custom draw or driving test.

## Before connecting

- Park outdoors on level ground, transmission in neutral, parking brake set, and engine state recorded. Keep a person at the controls whenever the engine is running.
- Confirm factory displays are normal and no warning/check-control message is active. Record any warning state without dismissing or suppressing it.
- Have the normal owner-operated iDrive restart available. Do not stop factory controllers, change coding, flash firmware, or run a V2 binary.
- Start a new evidence directory. Record local time, operator, repository revision, tool hashes, and vehicle/HU firmware identity.

## Ordered capture

1. **Re-identify the session.** Capture active Mac interface, address, route, HU/receiver identity, and the current 008 receiver inventory. Do not assume the 30 November IP tuple is still current.
2. **Preserve V1.** Capture running/healthy state, all 15 installed-file hashes, enable/disable state, relevant faults, and advancing RPM/frame/heartbeat. If any check differs, stop and investigate without drawing.
3. **Record factory baseline.** Photograph both displays. Log HUD mode, height, rotation, brightness setting (and observed level), normal/Sport mode, navigation state, radio state, speed/speed-limit visibility, and any warning/check-control state. Do not induce a warning.
4. **Correlate selected manual gear.** With the vehicle stationary and secured, record the owner's actual selected gear separately from any recommended gear shown. Capture repeated ordinary D031 replies and already-supported gear signals for each safely selected state: Neutral and gears 1–6. Do not infer gear from forward-drive status. If a gear is difficult to select safely, omit it and mark it missing. No diagnostic session changes or manufacturer-specific batches.
5. **Capture standard telemetry.** Use the support-bitmap-gated ordinary PID reader. Record raw reply, converted value, timestamp, engine state, and support page for RPM, coolant, standard road speed, oil temperature, module voltage, and barometric pressure. Query only advertised PIDs. Do not rev to pursue pressure or limiter data.
6. **Observe factory activity without overlays.** Record navigation prompt and radio changes only when naturally available. Photograph normal return on both displays. Observe warning/check-control behavior if it occurs naturally; do not trigger or hide one.
7. **Close out.** Re-read all V1 hashes/runtime state and compare to step 2. If any authorized diagnostic observer affected a session, stop it through its documented cleanup path. Verify the normal displays and V1 remain healthy before disconnecting.

## Required record for each gear observation

| Field | Value to record |
| --- | --- |
| Owner-labeled selected gear | Neutral / 1 / 2 / 3 / 4 / 5 / 6 |
| D031 raw reply | Full bytes, including NRC or timeout |
| Other supported gear signal | Name/source, exact raw reply, timestamp |
| Recommended gear | Exact display text or “not shown” |
| Engine/vehicle state | Engine running/off, clutch state, stationary confirmation |
| Repeat count | Count and interval |
| Interpretation | Leave unknown unless separate evidence validates the mapping |

## Stop conditions

Stop and preserve evidence if the identity changes, factory displays are abnormal, a warning is active or unclear, V1 hashes/runtime do not match, a read requires a session change, telemetry timing or responses are ambiguous, or a cleanup acknowledgement is missing. Never test custom graphics while a warning is active or unclear.

## Explicitly out of scope

No custom bitmap, factory TestBmp, PiP, V2 executable, firmware write, coding change, factory-controller stop, warning suppression, or controlled driving. Any future custom parked test requires a separate candidate-specific approval after revision-008 ownership, warning-safe removal, and loader/runtime gates pass.
