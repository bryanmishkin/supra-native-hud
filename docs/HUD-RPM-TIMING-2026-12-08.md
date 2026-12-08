# RPM and shift-cue timing — 8 December 2026

The offline candidate removes avoidable RPM polling and worker-wake delays. In the responsive **modeled-source/loopback** test, median threshold-crossing-to-selection-request time fell from 63.96 ms to 10.06 ms. This is not measured engine-to-windshield latency. Incoming EngineSpeed2 has no acquisition timestamp, and selection acknowledgement does not establish visible pixels. Accuracy of the physical shift cue remains unqualified.

Public 2.0/internal V2.3, installed software, firmware, menus, startup and V4 remain unchanged. Normal builds retain the released 100 ms RPM cadence. The new behavior requires explicit experimental compile flags; no faster candidate was installed or executed on QNX.

## Sources and the original delay

| Value | Actual production input | What the timestamp means |
| --- | --- | --- |
| RPM and shift trigger | Factory MOST/DSI EngineSpeed2, FBlock 5/instance 0, function `0xCD0`; registered client GET plus Status input | Head-unit callback receipt, not engine acquisition |
| Boost | HSFZ TCP 6801, UDS `0x22`, DME DIDs `0x4205` and `0x4201` | Valid pressure-pair receipts in the independent diagnostic owner |
| Manual gear | Same diagnostic owner, HSFZ/UDS `0x22`, DID `0x5940` | Valid mapped reply receipt |
| HP/TQ | Factory sport feed | Factory-published data, not wheel measurements |

The old 100 ms value is a configured polling interval, not a measured fixed end-to-end delay. The worker already notices newer RPM before its normal 100 ms cycle, but checks at 5 ms intervals. The unchanged-image 500 ms refresh does not delay changed pixels. Upload/selection/removal acknowledgements are synchronous; pressure and gear do not block RPM acquisition. The upstream sampling/filtering/cache behavior of EngineSpeed2 is not established by these tests.

Reanalysis of the longest retained post-restart car log (`00079.stdout`, SHA-256 `489dd2e7a21219a9e10677d9b9a822dc8e44c03182da398c45cbc3b5cbfbdcdf`) found 844 complete records and one incomplete final line. Forty-five distinct receipt-time gaps had median 53 ms, p95 94 ms and maximum 102 ms. Forty frame selections had receipt-to-selection-ACK median 17.5 ms, p95 30 ms and maximum 35 ms. The overlapping earlier copy was not counted again. This short retained window proves neither source freshness nor physical scanout time.

## Implemented candidate

`SUPRA_FACTORY_RPM_POLL_MS` selects an experimental 5–100 ms minimum interval; its default is 100. `SUPRA_FACTORY_RPM_FAST` additionally enables:

- Response-paced RPM requests: wait for validated source progress rather than enqueue timed retries behind a slow response. A matching invalid reply or send failure backs off 100 ms. Silence reaches the existing stale-source exit instead of generating a request backlog.
- A bounded condition-variable wake from the actual RPM callback into the worker. A changed sample already present before the wait is not lost. The worker retains its existing at-most-5 ms supervision wait, factory priority and flash checks.
- Unchanged native registration, destination/source validation, decoding, telemetry freshness rules, shift threshold/hysteresis, diagnostic polling and graphics ownership/cleanup.

Status has no request token here. A matching unsolicited Status can clear the pending state; this is **not** proof of one physically outstanding GET under every unsolicited-notification pattern. The host fixtures exercise request/reply, invalid-source, silence and detach behavior. The faster native service load and target scheduling remain to be measured.

The shift light still turns on at the configured threshold in the supplied RPM. Its 100 RPM release hysteresis does not advance onset. No prediction, smoothing or guessed earlier threshold was added. A stale source causes the existing withdrawal path: disappearance is loss of the cue, not evidence that the engine is below the threshold. Flash mode still intentionally contains off periods.

## Measured results

The real production feed, worker, renderer and wire serializer ran on the host with a disclosed modeled DSI boundary and loopback RIC peer. The fixture provides a known source clock, alternating threshold crossings and changing RPM digits. The peer decodes uploads and matches the complete RPM pixel region to the actual renderer, checks the shift pixel, then correlates each selected frame with its ordered production journal and source generation. These are not native receiver screenshots or a windshield refresh-rate measurement.

| Responsive source, modeled 3 ms service | Default 100 ms | Fast 10 ms | Fast 5 ms |
| --- | ---: | ---: | ---: |
| Recording | One 30 s run | Three separate 8 s runs | Three separate 8 s runs |
| Matched threshold crossings | 44 | 36 | 36 |
| Crossing → selection request, median | 63.96 ms | 10.72 ms | 10.06 ms |
| Crossing → selection request, p95 | 109.53 ms | 17.18 ms | 14.00 ms |
| Crossing → selection request, maximum | 112.61 ms | 19.59 ms | 16.63 ms |
| Receipt → selection request, median | 5.04 ms | 2.01 ms | 1.86 ms |
| RPM GET count | 285 | 1,664 | 2,539 |
| Worker frame count | 289 | 1,661 | 1,869 |
| Worker CPU / elapsed host time | 0.61 / 30 s | 1.23 / 24 s | 1.28 / 24 s |

There were no missed fully observed ON windows in the repeated fast runs. The 5 ms candidate had the best measured tail timing, with roughly 53% more RPM requests than the 10 ms candidate for less than 1 ms median improvement. Both are retained for comparison. These finite host results do not establish a safe target request rate or guaranteed worst-case latency. Receipt-to-selection statistics also include frames updating other fields while retaining the same RPM sample.

The source controls matter more than frame rate:

- With a deliberate 100 ms source cache, the corrected 5 ms candidate still had median crossing delay 77.0 ms and maximum 107.7 ms in the four-second test. Fresh reply timestamps did not make the cached reading fresh.
- Naive 5 ms polling produced a queue of 610 requests with the modeled 35 ms serial service. An initial 100 ms pending-request retry design also accumulated requests; it was rejected. Corrected response pacing held the maximum combined RPM/sport startup queue to four in those fixtures.
- Under that slow service, corrected 5 ms crossing delay was still median 88.4 ms, maximum 167.4 ms. It does not make a slow source fast. Six crossings per four-second matrix run are a limited sample.

Detailed counts and hashes are in [sanitized results](evidence/rpm-refresh-20261208.json). Raw ordered fixture records, decoded-frame hashes and failed attempts are retained privately in `outputs/v24-timing-20261208/`.

## Failure and lifecycle controls

- Pending silence produces one request, not repeated fast retries; wrong-source input does not release it. Valid/invalid replies, bounded retry, detach, wake-before-wait and timeout controls pass.
- Source loss at 900 ms produces the original `rpm_transport:factory feed stale` result and complete owned-resource cleanup for 20, 10 and 5 ms candidates.
- The 5 ms worker's cooperative factory-yield request and SIGTERM both release the loopback graphics resources and preserve the shared instance. Measured host cleanup was 3.55 ms and 7.82 ms respectively. This tests the established worker handoff contract, not every native warning or HMI behavior.
- The default factory-feed control passes without FAST enabled. The existing release binary is untouched.
- Fast 30 s and 20 s measurement attempts exceeded the bounded 1 MiB journal and correctly failed ordered-correlation assertions. Their failures are retained. We used separate 8 s runs rather than weakening evidence checks or enlarging production logging.

## Target artifacts and reproduction

`environment/build-rpm-timing-candidates.sh` builds only three separate candidate workers into a new `TIMING_OUTPUT`. The working retained licensed SDK was run in an isolated network-disabled container; source was copied and hashed, and unrelated containers were preserved. QNX 6.5 qcc/GCC 4.4.2, `gcc_ntoarmv7le_gpp`, GNU++98, `-O2`, warnings-as-errors.

| Private target artifact | SHA-256 |
| --- | --- |
| `supra-rpm-timing-20-qnx` | `d9e5e049351c72d6e18b48e17492c07f20f5cb46881d0611baec382a9414ce29` |
| `supra-rpm-timing-10-qnx` | `7d808539db22a3dd763ad7cf88b0f2ccc37f81772ccb4ae42ace5a942e6c9eaf` |
| `supra-rpm-timing-5-qnx` | `26a3bb3262dbd7afea76ccb89f6e2c884a632e529906cd229c652c973bd703c6` |

All three are ARM32 little-endian ELF executables, EABI flags `0x5000002`, interpreter `/usr/lib/ldqnx.so.2`. Required shared libraries are `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, `libc.so.3`. Static architecture/versioned-import checks against retained target libraries and the accepted worker baseline pass with zero unresolved strong imports. Optional weak toolchain imports remain disclosed in the private audit. This does not prove QNX execution, scheduler behavior, vehicle acceptance or visible timing.

The host benchmark uses `tests/factory_rpm_timing_boundary.cpp` instead of `vendor/nbt/src/dsi_client.cpp`. Compile the worker with `SUPRA_TEST`, `SUPRA_V23`, `SUPRA_V22`, `SUPRA_FACTORY_RPM` and the chosen timing flags, linking the existing core/bitmap/wire/navigation sources and pcap/pthread. `tests/rpm_timing_pixels.cpp` generates the reference using the production bitmap renderer. The scripts accept private output/profile paths; they never connect to a vehicle. For example, after building `worker-10` and `worker-5` and the reference:

```sh
python3 tests/rpm_refresh_benchmark.py --workers /private/fast-final \
  --profile /private/supra-profile.bin --reference /private/reference.bgra \
  --out /private/new-measurement --intervals 10 5 --duration 8 \
  --modes responsive --repeats 3
python3 tests/rpm_fast_handoff.py /private/fast-final/worker-5 \
  /private/supra-profile.bin /private/new-handoff-results
```

Use `--controls` for source-loss and `--modes cached-100ms slow-service` for the source controls. The tools refuse an existing output directory. Run them serially because the loopback peers use fixed ports. Do not interpret these commands as a car procedure.

## Remaining accuracy requirement

The acceptance metric is **actual engine threshold crossing → visible shift light**, including variation and missed cues, not nominal FPS or GET frequency. An illustrative 3,000 RPM/s rise and 100 ms delay would put the visible cue 300 RPM late; that is arithmetic, not a measured Supra condition.

Before claiming an accurate faster physical cue, establish the EngineSpeed2 producer's acquisition/cache timing (or measure it against an independently qualified RPM reference), then measure receipt → selection → physical visibility with a common timing basis. A cluster numeral alone is not automatically that reference. Also qualify actual request load, fresh-source gaps, target CPU/scheduler behavior, repeated threshold crossings and factory handoff on the selected candidate. No target session is authorized or requested by this offline work.

If the source itself is delayed, renderer optimization cannot recover the missing engine state. A different proven RPM source or separately validated prediction would be a separate design decision; neither is silently substituted here. Installed 2.0 remains the accepted build, and the fast candidates remain experimental.

## Recovery checkpoint

Engineering commit `e1819ad0cf737c634f9aacc6ab12949e19b3117d` is pushed on `v2-ux`. Private archive `Supra-RPM-Timing-20261208-Private.zip` contains the incremental Git bundle, source identities, target artifacts/audits, ordered fixture evidence and failed measurements. It is 4,284,186 bytes, SHA-256 `4bd81799b1f881dc6f7f58b2e026bf5a5368d631beac7145cce822c1d325b32a`. Drive metadata reports owner-only access and matching size/checksums; full downloaded readback and all 476 member hashes passed. The local verification record is under `outputs/rpm-timing-recovery-20261208/drive-readback.json`. The disposable Python dependency environment is excluded. This checkpoint text follows that archived engineering commit. `main`, V4 and the release tag were verified unchanged; untracked menu research remains untouched.
