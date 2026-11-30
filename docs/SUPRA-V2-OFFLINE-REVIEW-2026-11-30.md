# Supra V2 offline review — 30 November 2026

## Scope and disposition

This review reconciles the 25 November consolidated checkpoint into the existing `v2-ux` checkout, builds its two audit-only target candidates with the already-installed QNX SDP 6.5 image, reruns the checkpoint host evidence and reviews the nested gear/telemetry audits. The 30 November parked-car results below supersede this review's original “no vehicle connection” and “baseline not checked” statements. No software deployment, V1 file change, firmware write, or V2 target execution occurred. The candidates remain compile-only and are not authorized for installation or vehicle use.

The checkpoint worker is retained at [`candidate/v2-consolidated-2026-11-25/worker`](../candidate/v2-consolidated-2026-11-25/worker). It is kept as a separately versioned candidate instead of replacing the older `src/` path: the two branches have different worker architecture and the checkpoint README explicitly names this worker as authoritative for that package. The V1 source and historical rollback material remain untouched.

## Build and static target audit

The existing local Docker image `supra-qnx650-build:local` contains QNX SDP 6.5 at `/opt/qnx650`, with ARM GCC 4.4.2. No SDK reinstall was needed. `candidate/worker/build-target-audit.sh` built both audit-only candidates using `qcc -V4.4.2,gcc_ntoarmv7le_gpp`. The script's informational bare `qcc -V` line emits “no targets defined”; the explicit target compiler invocation succeeds. The audit-only gate still prevents live operation and the worker also has a compile-time deny for non-audit QNX builds until independent factory state and ownership admission exist.

| Candidate | SHA-256 | ELF / ABI | Imported symbols |
| --- | --- | --- | --- |
| `composite-64-audit-only-qnx` | `9e55321e8817988a441faf28470e87fcb595ed17932e779a965aced37afd71b4` | ELF32 ARM, little-endian, EABI5, `EXEC`, `/usr/lib/ldqnx.so.2` | All 152 strong imports resolve; 17 versioned; no missing dependency |
| `composite-68-audit-only-qnx` | `718959f7cc398c9cfc02a4d81ffde572babee16faa43609d52e3401cb20a7adb` | ELF32 ARM, little-endian, EABI5, `EXEC`, `/usr/lib/ldqnx.so.2` | All 152 strong imports resolve; 17 versioned; no missing dependency |

Direct dependencies are `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, and `libc.so.3`. Their exact ARM32/EABI5 copies were recovered from the existing November 16 runtime capture and hash-pinned locally. A defect in the static audit parser treated GNU readelf's QNX `bad section index[ N ]` export notation as an unknown single token, which falsely left ordinary libc symbols unresolved. The parser now recognizes these defined exports; three focused parser regressions pass, and a fresh Docker audit resolves all strong imports for both widths.

At the time of this initial offline review, the loader `/usr/lib/ldqnx.so.2` was not present in the captured runtime archive. During the parked session it was read from the vehicle twice, byte-identically: 490,310 bytes, SHA-256 `7d1199d75bd1187dc3e1842fa89320e9eb82d7215ccf4ce251edcf033cf46baf`, ARM ELF32 EABI5. The bytes are retained privately. This resolves loader-file availability but does not establish that either candidate loads, has complete runtime ABI compatibility, or executes on the target. Neither candidate was run.

Follow-up static inspection verified the two recovered reads have identical hashes. A focused ELF32 parser confirmed the loader is little-endian ARM, `ET_DYN`, EABI5 (`e_flags=0x05000002`), with five program headers and no `DT_NEEDED` dependencies. Both candidates retain the pinned hashes and ARM/EABI5 metadata, `/usr/lib/ldqnx.so.2` interpreter, and four direct dependencies listed above. The prior 152/152 strong-import audit remains applicable to those unchanged candidate bytes. The full repository auditor was not rerun with the loader because this execution shell has no GNU `readelf`, while the Docker API socket is denied; this does not invalidate the header/hash checks but leaves the actual loader/runtime gate open.

After Docker Desktop was confirmed running, the existing host-reproduction container was restarted and exited with status 0. At that time a filename scan of the existing local output tree and ZIP members found no loader; the later parked read recovered it directly from the vehicle. The Docker CLI socket remained inaccessible to this sandbox, so the rerun was initiated and observed through Docker Desktop.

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

The two ten-byte gear records remain separate. The receiver consumer selects local event 172 or 383 using coding at offset `0x23`, bit 3; event 172 has the fixed external-event mapping, but the upstream producer of 383 and the car's coding value remain unknown. Synthetic native selector behavior does not identify actual selected gear. On 30 November, ordinary `22 D0 31` returned `62 D0 31 FF 00`; D031 is confirmed readable on this car, but neither byte has validated selected/recommended-gear semantics. The owner labeled the stationary state neutral and reported no recommended gear shown; this is not a multi-gear correlation. Generic forward status is not selected gear.

Archived telemetry shows RPM and coolant replies. The charge-pressure and barometric community candidates have positive replies, and the pressure conversion was previously replayed against 560 raw replies and 120 logged frames. The evidence validates arithmetic, not sensor identity or calibration. The 30 November read-only parked session additionally confirmed ordinary standard DME replies for RPM (663.5 rpm), coolant (96 °C), road speed (0 km/h), oil temperature (103 °C), module voltage (14.840 V), and barometric pressure (99 kPa), after support-page gating. PID A4 was not advertised or queried. These are one-sample stationary readouts, not calibration or road validation. Manual selected gear, recommended gear, high-resolution speed, rev limit, and pressure under load remain unresolved. No candidate is enabled for display.

## Warning arbitration and existing-image removal

The monitor is passive and can revoke permission when factory activity appears. On foreign activity, transport ambiguity, or monitor loss, the worker deliberately avoids shared graph state cleanup; if a custom tile has already become visible, it may remain until separately removed. The host tests prove this is reported as uncertain cleanup, not safe warning arbitration. Sending a guessed cleanup or shared state transition during an unknown factory warning would be unsafe.

No code change can safely guarantee removal until the target has an independently verified ownership reservation for the worker's resource IDs and a tested removal acknowledgement path that remains valid during factory activity. The compile-time target deny stays in place. The precise missing dependency is a source-verified state/ownership adapter plus a safe custom-resource-only withdrawal contract; no warning-clear, stationary, HUD-enabled, or live ownership state is currently proved. The 408×132 factory TestBmp surface is not a substitute for a custom pixel binding.

## Vehicle state and next evidence gate

The 30 November live interface/routes and HU/receiver identity were captured, and the receiver matched the pinned revision-008 identity. V1 passed 15/15 installed-file checks before and after the authorized fixed factory-pattern batch. After normal iDrive restart, return verification passed all 15 hashes, healthy worker state, advancing heartbeat, and advancing RPM/frame samples; V1 was left running. The owner reported normal displays after each cleanup. The exact network tuple, brightness, and HUD mode are session-specific and must be re-read at a later visit. The larger fixed A102 RGB/grid/measurement patterns rendered on the windshield and were acknowledged cleanly; this does not establish custom-pixel binding, calibrated physical dimensions, or warning-time coexistence. A custom draw remains NO-GO until ownership/warning-removal gates pass and that exact parked test is authorized. Preserve V1 and private rollback artifacts. Do not flash, downgrade, terminate factory controllers, obscure speed/warnings, or perform moving validation with an experimental overlay.

## Running task ledger

| Workstream | State | Evidence / remaining dependency |
| --- | --- | --- |
| Repository reconciliation | Checkpoint and review committed on GitHub; local clone has uncommitted audit files | Checkpoint source kept separate from older worker tree; parser fix and this review retained; local Git network fetch remains unavailable |
| QNX audit-only compile | Done | Two ARM32/EABI5 hashes above; no execution |
| Import/dependency audit | Candidate imports pass; loader file/ELF metadata pass; target runtime still unverified | 152/152 strong imports resolve; private loader hash and ELF32/EABI5/ET_DYN metadata verified above; full loader execution and on-target compatibility remain unproven |
| Host checkpoint regressions | Pass | 818 assertions, 62 scenarios, 30 entrypoint tests, monitor corpus, optics |
| Gear / telemetry | Partially validated with parked read-only sample | Standard PIDs confirmed; D031 available but `FF 00` semantics and labeled manual/recommended-gear correlation remain open |
| Factory larger-area rendering | Confirmed for fixed factory patterns | A102 RGB/grid/measurement rendered on the windshield; photos do not prove arbitrary pixel control or calibrated bounds |
| Full custom HUD surface | Not established | No revision-008 arbitrary custom 408×132/full-width surface binding or independent ownership |
| Safe warning yield/removal | Not established | Ownership reservation and factory-safe removal contract missing |
| Current V1/vehicle baseline | Completed for 30 November session | 15/15 installed hashes before/after; owner restart and return checks passed; re-read on a future visit |
| Physical fixed-pattern validation | Completed for 30 November session | Three A102 factory patterns plus one grid observation repeat; clean stop ACKs and owner-confirmed disappearance |
| Physical V2/custom display validation | Not started | Requires warning-safe ownership/removal gate, candidate-specific audit, and separate explicit test authorization |

