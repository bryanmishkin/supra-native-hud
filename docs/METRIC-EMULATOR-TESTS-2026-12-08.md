# Configurable metric tests: 8 December 2026

## Result

**All 39 candidate metric frames passed through the running prepared 008 receiver application and matched the expected 230 × 36 HUD pixels exactly.** Both complete displays returned exactly to their starting images after resource withdrawal. All eight prepared runtime inputs and the retained original baseline were unchanged.

This is an offline development result on **feature/metric-emulator-tests-2026-12-08**, based on inventory commit **927fa95712bfc676b5a99dfa9be84e7d6fe655ba**. It is not a release or vehicle deployment. Public 2.0.0 and the installed internal V2.3 build remain the accepted baseline.

The tests establish that the tested metric values can be formatted, placed in each of five positions across the three existing layouts, transported through the existing Guidance ingress, and drawn correctly by the receiver. They do not establish live availability of a new vehicle signal. The native metric-selection menu and production acquisition wiring are still outstanding.

The [machine-readable summary](evidence/metric-emulator-tests-20261208.json) pins source identities, frame outcomes and the scope of each test group. Private execution evidence retains the initial failures, commands, response logs and complete screenshots.

## Executed tests

| Test group | Observed result | Scope |
| --- | --- | --- |
| Candidate receiver replay | 39/39 exact complete HUD frame matches; 179 successful protocol transactions | Running retained prepared 008 receiver application, synthetic metric samples, normal external Guidance ingress |
| Receiver cleanup | Zero changed pixels on both complete displays; all eight runtime inputs unchanged | HUD 480 × 240 and cluster 1280 × 480, same-host baseline |
| Existing receiver positive control | 85 submitted updates; 362 successful transactions; all 11 saved update screenshots exact on both displays | Only the 11 saved updates have separate pixel comparisons |
| Released-path regression | 162/162 complete output frames byte-identical to the inventory baseline | Candidate renderer with its new option left disabled |
| Generic slot rendering | 300 metric/value/position/layout cases, 135 unit-label placements, 104 invalid/overflow cases and six complete compositions passed | Host C++98 renderer; tach, shift priority and visibility preserved |
| Catalog and preferences | Format, unit, eligibility, source-age, malformed input and atomic-file checks passed | Candidate foundation; includes 200 writes concurrent with 2,000 reads |
| Existing native ARM controls | 5,420 case executions passed | Original sport-value, sport-wire and factory-gear routines with disclosed helper fixtures |
| Newly identified factory properties | 1,238 native parser cases passed across five properties | Original ARM parsers; constructor registration checked separately by static analysis |
| Existing host diagnostics | Seven C++ suites and eight Python methods passed | Existing boost, gear, sport-feed, asynchronous owner and diagnostics behavior |
| Diagnostic reader fault scenarios | 12/12 acquisition-only scenarios passed | Actual production reader classes against a loopback fault peer |
| Linux host renderer checks | Ten generated-surface parity cases passed; 12 existing emulator tests passed, two macOS-only tests skipped | Explicit Linux EGL context adapter for the existing OpenGL renderer |
| Complete worker/handoff | **Blocked before telemetry** | Executor rejects the required AF_UNIX control socket; the production guard was preserved |

AddressSanitizer and UndefinedBehaviorSanitizer were enabled for the relevant host C++ suites. LeakSanitizer could not run under this executor's ptrace environment and was disabled explicitly. These results do not establish leak freedom or target ABI compatibility. Existing native-settings callback tests also passed, but they use host framework stubs and do not boot the native menu.

## What the receiver actually displayed

The final frame generator uses canonical synthetic samples, the candidate formatter, the current C++ renderer and the existing production RLE encoder. An independent Python decoder checks each encoded payload before upload.

The 39 cases consist of:

- Ten rotations for each of three layouts, covering all ten metrics in every position.
- One unit-conversion composition per layout.
- One stale-oil composition per layout.
- One disabled-voltage-slot composition per layout.

Each comparison covers the full 230 × 36 HUD rectangle at (207, 55, 437, 91). A successful reply alone does not satisfy the assertion. The client waits for matching rendered pixels and records the saved full HUD and cropped image. After the run, a second audit reopened all 39 saved screenshots and compared them with the corresponding BGRA source files. All comparisons reported zero different pixels.

The run began after six consecutive exact matches to the verified same-host factory baseline on both displays, followed by an additional 15-second stability interval. Cleanup compared the dimensions and every RGB pixel of both complete displays. All 82 recorded source/input identities matched after the run.

![Actual receiver emulator crops with synthetic readings](design/metric-tests/receiver-metrics.png)

The image above uses actual saved receiver outputs, enlarged with nearest-neighbor scaling. It is not a photograph of the car. The readings are fixtures.

Observed frame waits were approximately 0.306 seconds median and 0.409 seconds maximum. Those intervals include emulation, host rendering and screenshot polling. They are not measurements of physical HUD latency or vehicle telemetry frequency.

## Candidate feature foundation implemented

The code adds an opt-in five-slot display contract, a stable metric catalog, a formatter, a dependency plan and a versioned selection file. The renderer option metricSlotsEnabled defaults to false, so the released rendering path remains selected unless a caller explicitly enables the candidate.

| Metric | Candidate key | Current eligibility in this code |
| --- | --- | --- |
| Engine RPM | engine_rpm | Existing released source |
| Boost pressure | boost_pressure | Existing released source; needs both pressure operands |
| Factory sport power | factory_power | Existing released source |
| Factory sport torque | factory_torque | Existing released source |
| Selected manual gear | manual_gear | Existing released source |
| Coolant temperature | coolant_temperature | Previously sampled Mode 01 candidate; requires explicit offline opt-in |
| Road speed | road_speed | Previously sampled Mode 01 candidate; requires explicit offline opt-in |
| Oil temperature | oil_temperature | Previously sampled Mode 01 candidate; requires explicit offline opt-in |
| Control-module supply voltage | control_voltage | Previously sampled Mode 01 candidate; requires explicit offline opt-in |
| Barometric pressure | barometric_pressure | Previously sampled Mode 01 candidate; requires explicit offline opt-in |
| Disabled position | off | No text |

The five additional sampled candidates are not enabled in a production picker. The formatter requires explicit target qualification, an original sample timestamp and a caller-supplied maximum age. It rejects stale or future timestamps, invalid values, nonfinite values, out-of-range values, invalid units and fractional gear values. An unavailable sample is rendered as dashes; the formatter does not turn it into zero or refresh its timestamp.

Temperature supports Celsius/Fahrenheit, speed supports km/h and mph, and pressure supports kPa, psi and bar. Factory power and torque retain their existing native units. Every supported minimum and maximum format was checked to fit the bounded text width. Whole-number kPa was selected to keep the most negative permitted boost value within five characters.

The renderer's 230-pixel font was missing characters needed by the new labels. Those glyphs were added, and each slot now fits within a separate box. Overflow and unsupported text use bounded fallback output. The original 150-pixel font and the default 230-pixel output were preserved.

The dependency plan deduplicates shared sources, keeps both boost operands, and retains RPM for the tachometer and shift lights even if the numeric RPM slot is hidden. It is a plan for the existing acquisition owner, not an implemented polling scheduler.

The selection format records five ordered stable metric IDs and units under a versioned header. The parser rejects unknown, partial, oversized, duplicate-position and embedded-NUL data while retaining the last good selection. Persistence uses a private temporary file, file synchronization and atomic rename. The concurrent test observed only complete old or new generations. Directory synchronization and power-loss durability were not tested or claimed.

### Sampled PID decoding

The candidate includes a strict decoder for the six previously captured Mode 01 payload types: 05, 0C, 0D, 33, 42 and 5C. It checks service, expected PID and exact payload length. The recorded examples decode to 96 °C coolant, 663.5 RPM, 0 km/h, 99 kPa barometric pressure, 14.840 V control-module supply and 103 °C oil.

These are decoder fixtures from the inventory evidence, not new live readings from this test session. ECU/transport correlation remains the acquisition owner's responsibility. The decoder clears validity on a failed response instead of attaching a fresh timestamp to an old value.

## New factory paths established in original ARM code

The original HMI image contains the following named property contracts. Their original status parsers executed successfully; their registration was connected to the indicated Vehicle function IDs through separate checks of constructor instructions, vtables and relocations.

| Original property | Vehicle function ID | Payload consumed | Cases |
| --- | --- | --- | ---: |
| COilTemperature | CE8 | One unsigned byte | 259 |
| CEngineTemperature | CB8 | Two unsigned bytes | 516 |
| CTyrePressure | C02 | Four unsigned 16-bit values, big-endian wire order | 102 |
| CTyreTemperature | C09 | Four unsigned 16-bit values, big-endian wire order | 102 |
| CBattery2 | CD9 | One unsigned byte | 259 |

**These IDs are factory property function IDs, not DME UDS DIDs.** The new tests do not resolve units, calibration, wheel order, the meaning of the two engine-temperature fields, or live publication on this car. CBattery2 is not established as a voltage signal.

The parsers accept all-ones values, so acceptance cannot establish a meaningful sensor reading. Truncated payloads invalidate the property without notifying observers. Bytes beyond the consumed fields remain unread by the field parser; complete-message framing needs separate handling.

The [factory-property report](FACTORY-METRIC-EMULATION-2026-12-08.md) documents exact original firmware hashes, modeled callback boundaries and reproduction. The five candidates remain discovery evidence rather than five new usable gauges.

## Diagnostic failures and recovery

The actual DiagnosticSession, BoostReader, ManualGearReader and HudCore classes were exercised in an acquisition-only executable against a localhost fault peer. All twelve scenarios passed: normal, fragmented, alive, gateway-error, unknown-zero, oversized, duplicate-reply, wrong-did, late-reply, recorded-sequence, sustained loss/recovery and close-after-reply.

Normal, fragmented and alive cases each completed 180 requests on one connection without pressure-reader failures. The tests checked response validation, source timestamps, invalidation, failed-stream replacement and recovery. No display resource, native menu, factory-monitor ownership or DME was involved.

The complete unchanged host worker compiled, but Monitor::listenControl failed before telemetry because this executor rejects AF_UNIX sockets with EPERM. Full worker ownership/handoff, stale-RPM integration and whole-gateway-outage integration therefore remain blocked here. The narrower reader tests must not be counted as full-worker passes.

Two initial fixture issues were retained and corrected: the analyzer treated a NoChange action as unavailable, and the fragmented localhost peer hit Linux Nagle/delayed-ACK timing beyond the unchanged 100 ms budget. The corrected peer uses TCP_NODELAY to isolate fragment handling. No production timeout was relaxed. See the [diagnostic summary](evidence/diagnostic-offline-tests-20261208.json).

## Initial receiver failure and host correction

The first positive control used the emulator's existing NumPy fallback on Linux. It received all 362 expected replies for 85 submissions, but the host renderer fell behind. At shutdown, 36 GPU chunks remained unprocessed and cleanup screenshots still contained earlier uploaded frames. A separate audit matched those images exactly to earlier source frames. That run remains a failed visual/cleanup test.

An opt-in Linux EGL context adapter then enabled the emulator's existing OpenGL rendering operations through Mesa llvmpipe. Ten small generated-surface comparisons against the software backend passed before the receiver controls were repeated. The adapter changes host context creation only. It does not modify the receiver images, drawing protocol, application logic or worker guards.

The adapter is separate from the repository's existing vivante-destination-clear.patch; both are disclosed. The HMIEmu source is pinned to 4323d0bd9c0cc57b5239618a5ed2f24f325939c6. The custom QEMU 11.1.3 executable used here has SHA-256 d6722bb9f10a627c7f1dee001578931d5ffec5b633e9cb87a8ecfbd2e1ae4cff.

The retained macOS factory reference and EGL factory reference differ by at most two channel levels. Consequently, readiness and cleanup used the independently verified same-host EGL baseline. Candidate bitmap comparisons used exact pixels, without a tolerance. No original baseline guard was weakened.

The [adapter report](LINUX-EGL-TEST-ADAPTER-2026-12-08.md), [parity evidence](evidence/linux-egl-parity-20261208.json), and [first-run forensic record](evidence/receiver-stock-render-lag-20261208.json) preserve that distinction.

## Remaining implementation and validation

1. Connect the tested selection model to the actual native settings controls and existing preference lifecycle.
2. Connect metric dependencies to the existing single acquisition owner; define source-specific polling and freshness from measured behavior.
3. Verify live publication and physical interpretation before exposing any new factory property.
4. Qualify the additional sampled Mode 01 metrics on the intended target, including unavailable states, coexistence and update behavior.
5. Run the complete native menu, target worker, handoff and restart tests in an environment that supports the required control sockets and target runtime.
6. Perform any vehicle validation only in a separately authorized session.

The repository now contains reproducible host, native-parser, reader-fault and receiver-replay tools. See [tool instructions](../tools/metric_inventory/README.md). No new live DID was established by synthetic input, and this work does not claim that arbitrary user-selected metrics are already available in the installed product.
