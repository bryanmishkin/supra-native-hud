# Compact graphical V2 — 230 × 36

The current V2 uses the largest externally rendered custom bitmap destination demonstrated by this branch: the Guidance road widget at 230 × 36. It contains a 24-segment tach, one shift light, RPM, PSI, HP and torque (lb-ft). The full 408 × 132 custom binding is not claimed. The larger text popup is historical research, not this performance layout.

The shift light is either steady or flashes at 4 Hz after the existing configured shift threshold. Five progressive lights have been removed from this wide layout. The existing 7000 RPM scale and 6500 RPM cue are display settings, not newly validated engine limits. The local settings menu saves steady/flash preferences; the emulator also demonstrates the corresponding graphical menu. A separate native iDrive settings prototype now binds framework focus/action callbacks to the preference bridge; native HMI loading and physical knob operation remain unverified.

HP and torque require explicitly validated inputs no older than 300 ms. Invalid, future, missing and stale values show dashes. The bounded combined worker now supplies native RPM, asynchronous pressure/PSI, factory sport HP/TQ and a factory gear candidate. Combined live availability is not yet established. The demonstration marks values SIM and uses synthetic 320 lb-ft, horsepower derived from simulated RPM, and 18 PSI. It does not prove actual engine power or pressure accuracy.

## Current combined worker — 1 December

![Actual receiver screenshot with synthetic telemetry](design/v2-combined-emulator.png)

This screenshot comes from the unchanged008 receiver running the actual host C++ worker. Inputs are explicit fixtures:6500 RPM, pressure difference100 kPa (14.5 PSI), gear raw7 (candidate display3), factory sport power403.2 and torque320. It is not a live car reading or execution of the QNX ARM binary.

The combined run passes340 acknowledged transactions,49 RPM samples per mode (100 ms median,200 ms maximum gap), isolated408-pixel HP/TQ expiry, a98-pixel flash-only change, and six zero-pixel full-display cleanup comparisons. All seven receiver firmware hashes match. The host loopback fault suite separately proves gear expiry and100 ms RPM acquisition despite pressure timeouts. The audited QNX kit and exact parked-car steps are in [V2-SPORT-CAR-TEST.md](V2-SPORT-CAR-TEST.md).

Gear is read from factory Vehicle property0x228, never calculated from road speed/RPM. The native decoder and property binding are proven offline; numeric mapping from the reference implementation remains a candidate for this manual-transmission car. Stale or unsupported values display a dash. Pressure uses the source already tested in the car on18 November, now on its own bounded reader thread. This combined build still needs a parked test before installation.

Reproduce the combined receiver proof from the workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-worker/run.py \
  --workspace . --output outputs/NEW-combined --combined --expire-sport \
  --worker outputs/NEW-offline/worker-factory
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-worker/analyze.py \
  --output outputs/NEW-combined
```

Build the host worker and run the complete regression first with `environment/test-v2-offline.sh PRIVATE_PROFILE NEW_OUTPUT_DIRECTORY`. Run these socket fixtures serially. Native decoder proof is reproduced by `tools/emulate_factory_gear.py PRIVATE_HMIMAIN PRIVATE_HMIBASE --output NEW_PROOF.json` using the pinned captured binaries. The following sections retain earlier-stage measurements; their RPM-only limitations describe those earlier runs.

## Timing and rendering

Only the new bounded `--parked-v2-wide-guidance-stopped` mode changes cadence: 100 ms target, matching the existing native RPM producer's 100 ms acquisition interval. It waits for a new source sample and keeps freshness, ACK, ownership and factory-handoff checks. V1 retains its original 250 ms worker cadence and default sport renderer. There is no queued frame backlog or full graph rebuild per update: upload next owned image, select it, remove the old image, verify absence. TCP_NODELAY is enabled for the new mode.

The paired008 emulator completed 85 synthetic frames and 362 successful transactions. Excluding initial setup, update transactions took median 11.67 ms, p95 14.46 ms, maximum 31.03 ms on this host. These are external upload/select/cleanup times, not measured windshield refresh or an assertion of the car's maximum frame rate. Selected screenshots deliberately hold frames for visual inspection. Native-RPM worker loopback produced 21 frames in the two-second case, with nineteen consecutive source gaps of 100 ms. Actual car latency remains unmeasured.

Normal cleanup returns both full emulator displays pixel-exactly to baseline; all seven checked firmware images remain unchanged. A separate interrupted run after flash-off passes318 transactions, exact two-display cleanup, and the same seven firmware hashes. The QNX ARM worker builds and passes the captured-runtime static audit; that is not target execution or installation.

## Reproduce offline

From the workspace root, build the synthetic generator and run the paired receiver:

```sh
c++ -std=c++98 -Wall -Wextra -Werror -Iwork/supra-native-hud/src \
  work/supra-native-hud/src/hud_core.cpp work/supra-native-hud/src/tach_bitmap.cpp \
  work/supra-native-hud/tools/v2_perf_demo.cpp -o work/supra-native-hud/build/v2-perf-demo
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-graphical/run.py \
  --workspace . --output outputs/NEW-v2-performance
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-graphical/analyze.py \
  --output outputs/NEW-v2-performance
```

The private exact008 runtime, original profile and emulator dependencies must already be present. This runner connects only to its new local emulator. Use `--cancel-after-frame 72` for interruption after the flashing example. Frames 69, 70, 71 and 72 show steady, settings, flash-on and flash-off; frame84 shows unavailable telemetry. Source-generated assets are not substituted for receiver screenshots.

## Temporary car candidate

Use the existing [bounded V2 procedure](V2-CAR-TEST.md) with the newly audited binary and original pinned V1 reference package. This remains a temporary RAM-only test; never run alongside V1 or replace its installed files. No car was contacted for this work.

Create local preferences:

```sh
python3 tools/v2_settings_menu.py --output /private/v2/settings.json
# Noninteractive equivalent: add --shift-mode steady or --shift-mode flash
```

Pass `--settings /private/v2/settings.json` to `run_v2_validation.py draw` (or `yield`) with the existing required kit/session arguments. Alternatively use `--wide --shift-mode flash`. Use `draw --sport` for RPM/gear/HP/TQ, or `draw-boost --wide --sport --seconds 30` after the existing pressure-probe and layout gates for the combined candidate. Synthetic values are never enabled in the QNX worker. All original admission, V1 pause, cleanup and return verification steps still apply. A normal owner restart restores unchanged V1. Neither simulator proof nor a completed build means the wide candidate is installed or approved for driving.

## Preservation

Eighteen original classic/sport/150×36 V2 outputs match the prior commit byte-for-byte. Bitmap sanitizer tests cover width, opacity, telemetry isolation, stale/future rejection, single-light flash isolation, settings selection and blank withdrawal. Existing V2 pressure/native-RPM loopback and V1 fault cases pass. The new mode separately passes timed stop, SIGTERM and cooperative factory yield. Original receiver firmware and installed V1 were not written.

## Native worker through paired008 — additional proof

The `v2-worker` runner now connects the actual host-built C++ worker to paired008 through a byte-preserving local TCP relay. Python creates the ordinary Guidance instance and records traffic/screenshots; it does not render, encode, select, or clean the worker's images. The existing host fixtures replace only the native RPM source and passive monitor boundary. This is stronger sender-path evidence than the earlier Python-driven synthetic demonstration, but still not execution of the QNX ARM binary or a live vehicle measurement.

The completed run has634 successful transactions,50 frames per five-second steady/flash run, and zero changed pixels on both full displays after each cleanup and at final exit. Median RPM sample gap is100 ms; maximum is200 ms in both modes. Steady mode has one settled visible frame; flashing has exactly two, differing only in216 pixels of the27×8 shift light. All seven receiver image hashes match. PSI/HP/TQ remain dashes, as expected from the native worker's RPM-only input.

Host worker SHA256: `2e4f17f33cb5f9bb96c924536e42a757e049e9c133f7ad6502c12f2b01d9dd1a`.

An initial harness attempt rejected an overly long UNIX socket path before drawing. The next comparison was invalidated by a factory low-fuel warning timing out; the custom gauge was gone, but baseline/final factory content differed. The final harness uses a short temporary journal path, waits for an observed normal-speed reference, and allows factory animations to settle. It does not invent a fuel input or suppress a receiver warning. Failed and passing evidence are retained privately.

Reproduce with the previously built host worker and private normal reference available:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-worker/run.py \
  --workspace . --worker outputs/v2-perf-worker-tests-2026-12-01/worker-final \
  --output outputs/NEW-native-worker-proof
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-worker/analyze.py \
  --output outputs/NEW-native-worker-proof
```

The current reference image dependency is `outputs/v2-native-worker-emulator-pass-2026-12-01/normal/graphical-cleared-hud.png`, an observed normal display from the earlier run. Its pixels, not only an acknowledgement, gate the new baseline. Runs remain serialized because the emulator work directory and loopback30502 are shared.

Factory torque source work now has a pinned `ActualValueTorque2` binding and a separate raw-only probe: [evidence and limits](V2-TORQUE-SOURCE.md). Live HP/torque remain disabled.

## Rebuilt emulator screenshot — requested preview

The C++ synthetic generator was rebuilt with warnings as errors and the bitmap tests passed AddressSanitizer/UndefinedBehaviorSanitizer. A fresh paired008 run completed85 simulated frames and362 acknowledged transactions. Upload/select/retirement time was10.29 ms median,15.56 ms p95,28.48 ms maximum; these are host emulator transaction timings, not car refresh measurements. Normal withdrawal left zero changed pixels on both HUD and cluster, with all seven checked receiver images unchanged. No car connection or V1 installation change occurred.

![Actual receiver emulator output; simulated telemetry](design/v2-performance-emulator.png)

Private evidence: `outputs/v2-performance-requested-preview-2026-12-01`. This screenshot shows the230×36 bitmap destination, not the full408×132 diagnostic area. Live performance telemetry integration remains incomplete.

## Factory-format input replay to receiver output

The separate `v2_factory_sport_demo.cpp` fixture now supplies synthetic C1F/C7A/C7B messages to the production parsers/readout aggregator before rendering. It does not directly assign HP/torque constants to the renderer: scale codes4/5 and percentages80/84 produce320 ft-lb and403.2 factory hp. RPM is synthetic and boost remains unavailable. A final frame expires performance inputs, producing dashes. Only matching unit enums are passed to the fixed HP/TQ labels.

![Factory-format fixture output in receiver](design/v2-factory-sport-active.png)
![Expired performance readings](design/v2-factory-sport-stale.png)

The generator builds with warnings-as-errors and ASan/UBSan;85 frames pass its assertions. Paired008 accepts362 external bitmap transactions; update timing median9.99 ms/p9512.92 ms/max26.00 ms. Normal cleanup changes zero pixels in either display; seven checked firmware images match. This is synthetic input through real decoding/composition/rendering and external receiver selection, not captured vehicle telemetry, native DSI acquisition, or a QNX worker installation. V1 is unchanged.

Reproduce by building `tools/v2_factory_sport_demo.cpp` with `src/hud_core.cpp`, `src/tach_bitmap.cpp`, include paths `src` and `vendor/nbt/src`, output `build/v2-factory-sport-demo`. Add `--factory-sport-fixture` to the documented v2-graphical runner; use the same analyzer. Private evidence: `outputs/v2-factory-sport-render-2026-12-01`, including `normal/factory-readings.csv`.

## Explicit native sport candidate

`--parked-v2-wide-sport-candidate` adds factory sport acquisition to the wide worker, bounded to30 seconds. It uses the existing DSI client and native RPM feed; default V1 and ordinary V2 modes do not enable extra property requests. The explicit mode adds C7B GETs at100 ms and C1F/C7A GETs each second. Only the verified provider registration/registry permits polling. Disconnect, registry loss, send failure and invalid data reset performance state. Rendering preserves fixed HP/ft-lb labels only when matching unit enums are present; other units remain unavailable. Boost remains unavailable.

The actual acquisition polling loop was executed against a recording DSI boundary with ASan/UBSan: default mode sends only CD0; sport requests are GET-only, expected identity and empty body, bounded cadence, and absent after registry/subscription/detach failures. This test does not exercise the real DSI library. Host worker boundary fixtures pass timed stop, SIGTERM, cooperative factory yield and expired readings, all with verified resource cleanup. The original wide mode passes its same three cleanup cases. A31-second sport request is rejected before I/O.

The final QNX ARM worker builds with warnings-as-errors and passes the captured-runtime dependency/import static audit. No binary was executed on the vehicle; installed V1 and receiver firmware remain unchanged. This is a new candidate, not an installed or road-validated release. Actual worker replay through paired008 and read-only car availability/unit validation remain outstanding. Private build/audit: `outputs/v2-sport-worker-build-2026-12-01`; loopback evidence: `outputs/v2-sport-worker-integration-2026-12-01`.

## Actual sport worker: paired008 result

The host-built sport worker now passes the paired008 relay test with production parsing/readout/rendering and synthetic factory-format telemetry at the acquisition boundary.634 transactions succeed; each five-second mode records49 samples,100 ms median sample gap and200 ms maximum. Steady mode has one visible frame; flash has two, differing only in216 pixels inside the27×8 shift light. All six HUD/cluster cleanup comparisons are zero pixels, and seven receiver image hashes remain unchanged.

![Actual sport worker in receiver emulator; synthetic input](design/v2-sport-worker-emulator.png)

The screenshot is synthetic input despite the native worker not drawing a SIM label. It does not establish real DSI acquisition or on-car performance accuracy. Host fixture binary SHA256: `579ad487716f7b31d2a464c892ea393c9f814e28a263c605b3e8734bfe9a773a`. Run `v2-worker/run.py --sport --worker outputs/v2-sport-worker-build-2026-12-01/worker-parser-fixtures` with the documented workspace/output arguments, then its analyzer. Evidence: `outputs/v2-sport-native-worker-emulator-2026-12-01`.

The [next car test and cleanup](V2-SPORT-CAR-TEST.md) and exact RAM-only kit are prepared. Runner `--sport` selects the bounded candidate without modifying installed V1. Seven validation-runner tests pass; four parser-backed worker loopback cases cover normal stop, signal, factory yield and stale data. Car availability, unit agreement, physical visibility and measured target latency still require the disconnected vehicle. Boost remains unavailable and the shift menu remains a local configuration tool.

## Rising wave tach

The owner-requested tach treatment is now a rising S-shaped envelope across the24 segments. Geometry follows smoothstep `t*t*(3-2*t)`, with a common bottom edge and increasing height toward the shift light. RPM controls the illuminated front; there is no clock-driven decoration or extra frame scheduling. The existing single shift light and numeric fields remain in place. V1 and the150×36 renderer are unchanged.

![Wave tach in receiver emulator, simulated inputs](design/v2-wave-emulator.png)

The85-frame factory-format fixture replay passes362 transactions, zero changed pixels after cleanup in both displays, and seven unchanged firmware hashes. Upload/select/retirement timing is9.34 ms median/13.26 ms p95/24.37 ms maximum in this host emulator. Bitmap sanitizer checks pass. The updated QNX binary builds and passes the static runtime audit. Use the new wave kit in V2-SPORT-CAR-TEST.md; the earlier kit is superseded for this appearance.

The same candidate also fixes a callback gate found by the new serialized-message regression test: sport data is ignored until device-control subscription succeeds. Registration, wrong-provider, Status/Error, registry loss, detach and recovery tests pass under ASan/UBSan; the rejected-subscription test failed before this fix. Default V1 acquisition behavior is unchanged.

## Wave worker: expired performance data

The actual C++ wave worker now passes a paired008 run where synthetic factory-format performance input stops after400 ms. The production300 ms freshness rule withdraws HP/TQ while keeping fresh RPM and the shift indicator active.634 external transactions pass; steady and flash each record49 samples,100 ms median/200 ms maximum source gap. Six full-display cleanup comparisons remain zero, and all seven receiver image hashes match.

Five captured valid frames differ from settled unavailable output by408 pixels exclusively within the performance-number rectangle338,74–419,89. Flash still changes only216 pixels in the single light. The initial analyzer's steady-state assertion failed because its old frame10 cutoff included the valid-to-stale transition at frame11. The expiry analysis now checks both the isolated transition and settled frames15–35; the run was not restarted or its images modified.

Reproduce with `v2-worker/run.py --sport --expire-sport` and the built wave host fixture worker, then its analyzer. This remains synthetic input at the acquisition boundary; no live DSI or car accuracy claim. Private evidence: `outputs/v2-wave-worker-expiry-2026-12-01`. QNX car kit audit and preserved V1 manifest were independently reverified.

## Shift menu state and controller boundary

`src/v2_shift_menu.hpp` implements explicit open, two-entry directional selection, confirm/save, cancel and10-second inactivity timeout. It requires parked/owned conditions when opening and processing events; loss of either or a reversed clock cancels without saving. The factory-format demo now drives this state machine at frames60/61/70/71, replacing hardcoded menu/mode choices. All85 generated bitmaps match the previously receiver-tested wave sequence byte-for-byte. State tests pass ASan/UBSan, covering save/cancel, timeout boundaries, loss of ownership, movement, clock reversal, zero-delta and closed-menu events.

This module is transport-independent and is not yet enabled by car controls. The local reference `work/nbt-reference/milestone-7/src/car/ccs_input.cpp` has an observe-only controller route for E5 C46/C47 and older C10/C20 messages. Its comments explicitly state that the factory HMI keeps receiving the same events; its capture tests are reference-project evidence, not this Supra's controller validation. No event subscription, interception or input takeover has been added to V1 or the car candidate. A shared knob cannot simply be connected to this menu without proving focus/ownership behavior. Local saved steady/flash preferences remain the available car-test setting mechanism.

Private menu verification: `outputs/v2-shift-menu-state-2026-12-01/verification.json`. The current audited wave car kit is unchanged by this offline module.

## Compact shift light and gear

The owner requested gear and a shorter light closer to the tach. The light is now14×7 at194,1, immediately after the wave; previously it was27×8 at202,0. The freed top-right space holds a small G label and a gear glyph. Gear supports1–6, N(0), R(-1), with a dash for absent, unvalidated, stale/future, fractional or out-of-range inputs. Its timestamp window is300 ms. The native worker currently has no verified gear input and therefore shows a dash; the explicitly synthetic emulator fixture shows3 and expires it on the last frame. No speed/RPM ratio or gear value is invented for live use.

![Gear and shorter shift light in receiver emulator; simulated inputs](design/v2-wave-gear-emulator.png)

Bitmap sanitizer tests cover gear isolation/freshness/bounds/N/R and the new isolated flash rectangle. The85-frame paired008 run passes362 transactions, exact two-display cleanup and unchanged seven firmware hashes. Update timing:10.18 ms median/13.12 ms p95/23.97 ms maximum on the host. The updated QNX worker builds and passes static audit. Current private kit is `outputs/v2-gear-car-kit-2026-12-01`; earlier visual kits are preserved but superseded. V1 is unchanged.


## Swapped gear and shift light; edge cleanup

Gear now sits directly after the tach wave (G centered196; gear centered205), followed by the14×7 shift light at215,1. The larger glyph strokes use4×4 coverage only at exposed corners; internal joins stay solid and one-pixel labels stay crisp. Tach segment corner radius is0.85 pixels. This preserves the230×36 canvas and existing RPM mapping. V1 and the150×36 renderer are unchanged. Native resolution still limits small diagonal detail.

![Polished receiver emulator output; simulated gear and performance](design/v2-polished-emulator.png)

Sanitizer tests pass, including independent gear and flash regions. The initial polish run passes85 frames/362 ACKs and unchanged firmware, but full-display cleanup comparison is inconclusive: its baseline contains a factory refuel popup, while final output returns to normal speed. The repeat waited75 seconds for factory startup to settle: all362 ACKs passed, complete HUD/cluster cleanup differences were both zero, and all seven firmware hashes matched. Final evidence: `outputs/v2-polished-settled-render-2026-12-01`. Host update timings: 10.32 ms median, 14.09 ms p95, 27.61 ms maximum; these are not car optical refresh measurements. QNX build/static audit pass. Current private prepared kit: `outputs/v2-polished-final-car-kit-2026-12-01`. Gear3 is synthetic; live gear remains unavailable.


## Pre-car readability, motion, refresh and recovery checks

Wide V2 now compares encoded pixels before uploading. It still obtains/checks fresh inputs and runs factory monitoring every cycle (100 ms target). Changed pixels—including flash phase and freshness withdrawal—are sent on that cycle; identical content is refreshed only after at least500 ms. No frames are queued, no telemetry is averaged, and the V1/narrow-V2 upload path retains its previous behavior. ACK, ownership and cleanup checks are retained. `v2_upload` journal records distinguish skipped uploads from new displayed frames.

The actual host worker through unchanged paired008 received49 RPM samples in each five-second steady/flash trial:100 ms median gap,200 ms maximum. Compared with the retained pre-optimization expiry run, uploads changed from50 to9 in steady mode and50 to41 in flash mode; total requests fell from634 to334. Performance expiry still changed only the408-pixel HP/TQ number region; flashing changed only the98-pixel light. Six full-display cleanup comparisons were zero; all seven receiver images matched their original hashes. Evidence: `outputs/v2-refinement-worker-2026-12-01`. This uses synthetic feed/passive-monitor fixtures, not live DSI or an optical-refresh measurement.

Seven loopback worker checks passed: steady duration, SIGTERM during a skipped-upload interval, cooperative factory yield during that interval, performance expiry, flash mode, stale RPM, and a rising RPM feed. The rising feed produced20 uploads in two seconds; steady content produced4. Stale RPM exited with `rpm_transport:factory feed stale` and verified cleanup rather than retaining old numbers. All seven cases removed owned resources. The broader existing V1/V2 offline suite passed, including busy resources, lost ACK, bad replies, monitor loss, sequence wrap and pressure variants. For uncertain ACK/ownership cases, the existing fail-closed behavior correctly reports cleanup as unverified; these are not claimed as successful withdrawals.

The85-frame production-renderer visual stress sequence covers ascending/descending RPM, R/N/1–6, invalid/future gear, all numeric glyphs,2000 HP/TQ,−30.0/60.0 PSI, flash phases, exact300/301 ms freshness boundaries, invalid inputs, blank output and recovery. Checks confirm monotonic segment progression, isolated flashing, field margins and no stale digits. Local rendering cost was10 μs median/13 μs p95/17 μs maximum on this host. Its separate receiver replay passed362 ACKs, exact HUD/cluster cleanup and unchanged firmware, with10.40 ms median/13.38 ms p95/26.71 ms maximum update transaction time. The preview uses synthetic gear/boost/performance values; their live availability is unchanged.

![Actual receiver screenshot with synthetic refinement sequence](design/v2-refinement-emulator.png)

[Readability cases](design/v2-refinement-readability.png) · [Production-renderer motion preview, synthetic](design/v2-refinement-motion.gif)

Reproduce local cases with the built `v2-refinement-demo OUTPUT`, then `tools/review_v2_refinement.py OUTPUT`. Receiver replay uses `v2-graphical/run.py --workspace WORKSPACE --output NEW_OUTPUT --refinement-fixture` and its analyzer. Actual-worker expiry proof uses `v2-worker/run.py --sport --expire-sport --worker HOST_WORKER` with workspace/output arguments and its analyzer. `tests/v2_wide_integration.py WORKER PROFILE NEW_OUTPUT --sport` runs the seven worker cases. Never run concurrent tests that bind the same loopback port.

The updated QNX binary builds and passes static dependency/ABI checks. Current RAM-only kit: `outputs/v2-refinement-car-kit-2026-12-01`. Installed V1 and receiver firmware remain unchanged. Windshield readability, live telemetry availability, actual QNX execution and on-car control integration still require their respective car validation; this refinement does not establish them.

## Native settings path and preference bridge — 1 December

The retained NBT-AAD `rhmiapp/nbt_aad_app.cpp` provides a concrete framework route: a native iDrive checkbox action and an hmiState focus callback. This is preferred over intercepting copied controller packets. The new `tools/v2_native_settings.cpp` registers action24 and state10 focus notifications, reads the existing setting on focus, and atomically writes steady/flash only while its own initialized app has focus. Focus loss, finalization, write failure and malformed files are tested. It does not request/reclaim focus, intercept keys, control the engine, write V1 files or modify receiver code.

Static verification against the captured `libAppFramework.A.so` found the full PluginApp vtable is172 bytes (43 words), larger than the34-slot reference assumption. The prototype copies all43 words; slots22/23 resolve to native onInit/onFinalize. `tools/audit_v2_settings.py` pins the framework hash and verifies the ARM shared object, exported pluginAppInfo and all strong imports. These checks are ABI evidence, not native plugin execution. Source attribution is retained.

The RAM bridge is `/tmp/supra-v2-settings/shift-mode`, containing exactly `steady\n` or `flash\n`. Before a future native-settings trial, a separately reviewed setup must create its private RAM directory and initial preference matching the selected mode. The wide worker reads it only when `SUPRA_V2_SHIFT_MODE_FILE` explicitly names it; ordinary runs and V1 do not use it. It checks the file at each input cycle, rejects symlinks/invalid contents, and falls back to the configured startup mode when unavailable. Atomic replacement prevents partial settings. The twelve-case combined suite includes a steady→flash→steady update while the worker runs; only the shift-light pixels change and RPM sampling remains100 ms. The existing Python/local settings path remains supported.

Build the prototype with `environment/build-v2-native-settings.sh` under the established QNX SDK and `SUPRA_RUNTIME` pointing to the captured libraries. Audit with `tools/audit_v2_settings.py --binary LIBRARY --runtime CAPTURED_RUNTIME --output AUDIT.json`, then package with `tools/prepare_v2_native_settings.py --binary LIBRARY --audit AUDIT.json --output NEW_DIRECTORY`. Current package: `outputs/v2-native-settings-prototype-final-2026-12-01`. It includes its XML, English text DBs, shared library, audit and explicit prototype status; it contains no installation script. Framework load, XML/entry admission, focus delivery and real knob operation remain unverified. The receiver emulator does not run the head-unit PluginApp loader, so it cannot settle those checks.

The alternative raw-controller adapter `src/v2_controller_menu.hpp` is tested with CCS35up-format synthetic messages: OPTIONS opens, rotation selects, a matched push/release confirms, BACK/foreign keys cancel. It requires separately established input focus as well as parked/display ownership. Wrong identities, malformed packets, duplicate counters, stale/reversed time, implausible rotation and disconnects cannot save settings. It is not wired into the car worker. Its factory-format demo passes85 receiver frames,362 transactions, exact two-display cleanup and unchanged firmware. This tests the decoder/menu/rendering path with synthetic focus authority, not real input ownership.

The final regression has52 socket cases (14 V2,12 V1,14 native-RPM V2,12 combined), plus controller, observer, native-settings and telemetry-summary unit checks. A pre-existing yield-fixture race was corrected by waiting for the completed second frame journal rather than the second upload, which can precede presentation. Failed-run evidence is retained separately from the passing rerun.

Final preference-bridge receiver proof (`outputs/v2-settings-bridge-emulator-2026-12-01`) passes346 transactions,49 RPM samples per mode (100 ms median/200 ms maximum),98-pixel flash-only change,408-pixel HP/TQ expiry and six zero-pixel cleanup comparisons. Each fixture sets the startup environment to the opposite shift mode; the RAM preference file wins. All seven receiver hashes match. This proves the actual host worker consuming the bridge through the unchanged receiver, not the native PluginApp loader.

![Controller-format fixture selects Flash in the HUD menu](design/v2-controller-menu-emulator.png)

The image above is the alternative HUD menu exercised with synthetic controller messages/focus. The native iDrive checkbox prototype has no real-HMI screenshot yet.
