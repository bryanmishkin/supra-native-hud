# Supra V2 offline review — 30 November 2026

## Scope and disposition

This review reconciles the 25 November consolidated checkpoint into the existing `v2-ux` checkout, builds its two audit-only target candidates with the already-installed QNX SDP 6.5 image, reruns the checkpoint host evidence and reviews the nested gear/telemetry audits. No vehicle connection, software deployment, V1 change, firmware write, or target execution occurred. The candidate remains compile-only and is not authorized for installation or vehicle use.

The checkpoint worker is retained at [`candidate/v2-consolidated-2026-11-25/worker`](../candidate/v2-consolidated-2026-11-25/worker). It is kept as a separately versioned candidate instead of replacing the older `src/` path: the two branches have different worker architecture and the checkpoint README explicitly names this worker as authoritative for that package. The V1 source and historical rollback material remain untouched.

## Build and static target audit

The existing local Docker image `supra-qnx650-build:local` contains QNX SDP 6.5 at `/opt/qnx650`, with ARM GCC 4.4.2. No SDK reinstall was needed. `candidate/worker/build-target-audit.sh` built both audit-only candidates using `qcc -V4.4.2,gcc_ntoarmv7le_gpp`. The script's informational bare `qcc -V` line emits “no targets defined”; the explicit target compiler invocation succeeds. The audit-only gate still prevents live operation and the worker also has a compile-time deny for non-audit QNX builds until independent factory state and ownership admission exist.

| Candidate | SHA-256 | ELF / ABI | Imported symbols |
| --- | --- | --- | --- |
| `composite-64-audit-only-qnx` | `9e55321e8817988a441faf28470e87fcb595ed17932e779a965aced37afd71b4` | ELF32 ARM, little-endian, EABI5, `EXEC`, `/usr/lib/ldqnx.so.2` | All 152 strong imports resolve; 17 versioned; no missing dependency |
| `composite-68-audit-only-qnx` | `718959f7cc398c9cfc02a4d81ffde572babee16faa43609d52e3401cb20a7adb` | ELF32 ARM, little-endian, EABI5, `EXEC`, `/usr/lib/ldqnx.so.2` | All 152 strong imports resolve; 17 versioned; no missing dependency |

Direct dependencies are `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, and `libc.so.3`. Their exact ARM32/EABI5 copies were recovered from the existing November 16 runtime capture and hash-pinned locally. A defect in the static audit parser treated GNU readelf's QNX `bad section index[ N ]` export notation as an unknown single token, which falsely left ordinary libc symbols unresolved. The parser now recognizes these defined exports; three focused parser regressions pass, and a fresh Docker audit resolves all strong imports for both widths.

The loader `/usr/lib/ldqnx.so.2` was not present in the captured runtime archive. Therefore the static import/dependency gate passes, but loader bytes, actual QNX loader behavior, full runtime ABI, and on-device compatibility remain unverified. Neither binary was run.

After Docker Desktop was confirmed running, the existing host-reproduction container was restarted and exited with status 0. A fresh filename scan of the existing local output tree and its ZIP members found zero `ldqnx.so.2` copies; no loader was recovered. The Docker CLI socket remains inaccessible to this sandbox, so the rerun was initiated and observed through Docker Desktop.

## Reproduced offline evidence

- The checkpoint's 818 guard assertions passed. The five-capture factory coverage corpus comprises 90,355 packet records, 124 streams, and 29,912 SOME/IP messages. The expanded differential replay across available historical ZIP inputs processed 385,223 complete packet records from 54 distinct PCAPs, with zero weakened classifications.
- The monitor integration delivered all 149 newly classified archived packets through the actual host monitor code; six monitor-state failure checks passed. This queue is host-only and never opens a vehicle socket.
- The full/retained mock workers passed 62/62 scenarios at widths 64 and 68. The 30/30 audit-only entrypoint checks passed. Fault cases with lost upload/removal/graph acknowledgement, invalid replies, factory activity, monitor loss, or retained resources correctly report cleanup as unverified. A passing injected-fault scenario does not mean the cleanup succeeded.
- The two source photographs match their archived SHA-256 values. Independent optical measurement reruns reproduce width ratios 41.86% and 41.61%, with apparent separation of 13.29 and 13.55 primary-equivalent columns. That supports two distinct bitmap regions; it does not establish a contiguous framebuffer, absolute HUD raster, a larger custom surface, or flicker performance.
- Resource replay found seven uniquely correlated factory method-1 creation exchanges and 3,385 valid upload envelopes scoped to the 24-PCAP checkpoint corpus. They use the observed B006/B00E factory handles. No separately owned application surface or arbitrary 408×132 pixel-binding route was established.
- The separate legacy project suite reported 438 Python cases: 389 passed and 49 blocked by sandbox socket binding or unavailable `pyelftools`; the 13 native C++ targets and 10/10 HUD self-tests passed. The gear evidence package's 14 tests and the gear/diagnostic/ingestion package's 44 tests also pass on this Mac.

Detailed raw packet outputs, synthetic bitmap frames, audit binaries, and private QNX libraries stay out of Git. The reproducible source and this sanitized result are tracked; the full working evidence remains in the local project evidence directory.

## Firmware and rendering conclusions

The local recovered `HmiMain3D` is 59,792,948 bytes, ELF32 ARM EABI5, SHA-256 `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935`. Its digest matches the historical manifest. One exact-size standalone member with that digest was found in the 230 ZIP archives scanned locally. Existing cross-reference work in `docs/HUD-CAPABILITY-MAP.md`, `docs/HMI-RIC-RECEIVING-BACKEND.md`, `docs/HUD-ROOT-TRANSPORT-2026-11-20.md`, and `docs/MAIN-HUD-RENDERER-STATUS.md` traces factory resource creation, text/bitmap consumers, and head-unit display candidates. It does not prove an independent full-width windshield surface, arbitrary pixel access, layer priority, or native animation access for this custom worker.

The two ten-byte gear records remain separate. The receiver consumer selects local event 172 or 383 using coding at offset `0x23`, bit 3; event 172 has the fixed external-event mapping, but the upstream producer of 383 and the car's coding value remain unknown. Synthetic native selector behavior does not identify actual selected gear. D031 is listed as a pending request in the diagnostic evidence package; the captured probe arrays contain no D031 reply, positive or negative. Generic forward status is not selected gear.

Archived telemetry shows RPM and coolant replies. The charge-pressure and barometric community candidates have positive replies, and the pressure conversion was previously replayed against 560 raw replies and 120 logged frames. The evidence validates arithmetic, not sensor identity or calibration. High-resolution speed, standard oil temperature, battery voltage, rev limit, manual gear, and several other fields remain unvalidated or untested. No candidate is enabled for display.

## Warning arbitration and existing-image removal

The monitor is passive and can revoke permission when factory activity appears. On foreign activity, transport ambiguity, or monitor loss, the worker deliberately avoids shared graph state cleanup; if a custom tile has already become visible, it may remain until separately removed. The host tests prove this is reported as uncertain cleanup, not safe warning arbitration. Sending a guessed cleanup or shared state transition during an unknown factory warning would be unsafe.

No code change can safely guarantee removal until the target has an independently verified ownership reservation for the worker's resource IDs and a tested removal acknowledgement path that remains valid during factory activity. The compile-time target deny stays in place. The precise missing dependency is a source-verified state/ownership adapter plus a safe custom-resource-only withdrawal contract; no warning-clear, stationary, HUD-enabled, or live ownership state is currently proved. The 408×132 factory TestBmp surface is not a substitute for a custom pixel binding.

## Vehicle state and next evidence gate

No current network configuration, V1 running/paused state, installed hashes, factory warning state, HUD settings, or target identity was re-read this session. The prior address tuple and historical V1 state are not assumed current. Before any draw experiment, first perform the prepared parked read-only baseline and identify current vehicle/HU state. A follow-on custom draw is still NO-GO until the ownership/warning-removal gate above passes and the owner authorizes that exact parked test. Preserve V1 and its private rollback artifacts. Do not flash, downgrade, terminate factory controllers, obscure speed/warnings, or perform moving validation with an experimental overlay.

## Running task ledger

| Workstream | State | Evidence / remaining dependency |
| --- | --- | --- |
| Repository reconciliation | Checkpoint and review committed on GitHub; local clone has uncommitted audit files | Checkpoint source kept separate from older worker tree; parser fix and this review retained; local Git network fetch remains unavailable |
| QNX audit-only compile | Done | Two ARM32/EABI5 hashes above; no execution |
| Import/dependency audit | Pass, runtime gate incomplete | 152/152 strong imports resolve; local file and archive scan found no exact loader |
| Host checkpoint regressions | Pass | 818 assertions, 62 scenarios, 30 entrypoint tests, monitor corpus, optics |
| Gear / telemetry | Partially validated offline | Gear source and live candidate correlation still require read-only labeled vehicle data |
| Full HUD surface | Not established | No arbitrary custom 408×132/full-width surface binding |
| Safe warning yield/removal | Not established | Ownership reservation and factory-safe removal contract missing |
| Current V1/vehicle baseline | Not checked this session | Parked read-only connection required |
| Physical display validation | Not started | Requires closed safety gates, operator presence, and separate explicit test authorization |

