# RPM age and 25/50 ms qualification — 8 December 2026

The experimental fast worker meets **25 ms p95 / 50 ms maximum in the responsive modeled-source test**, including first-flash onset. It also renders changing frames through the unchanged native paired008 receiver and restores both displays after withdrawal. **Engine-to-windshield timing is not qualified.** Cached input or slower display transactions can exceed either target. Installed/public 2.0, its immutable release, startup, menus, firmware and V4 are unchanged.

This extends the [existing timing candidate](HUD-RPM-TIMING-2026-12-08.md). FAST remains opt-in; no vehicle connection or deployment occurred. [Sanitized measurements and input identities](evidence/rpm-source-age-20261208.json).

## Source-age trace

Production RPM is factory DSI/MOST Vehicle.EngineSpeed2 (`05/00`, function `0xCD0`, validated source `0x5000`), not the boost/gear HSFZ connection. Its exact two-byte value is quarter-RPM. `Sample.at` is callback receipt time, **not ECU acquisition time**. The existing journal field `source_to_ack_ms` also measures from receipt; its name does not establish source age.

The exact captured HMI registers parent subobject `+0x4584` as `0xCD0` at `0x2478870`. Its constructor relocation resolves to `CPxyVehicle::CEngineSpeed2`, vtable `0x39d9f28`, Status decoder `0x24625d4`. That decoder calls the native UInt16 reader, stores the value at `+0x78`, marks validity and notifies observers. **527 native controls passed**, including repeated values, byte order, endpoints and short reads. Modeled boundaries are an in-memory stream and validity/notification/error sinks. The native parser consumes no acquisition timestamp. It does not itself require end-of-payload; the production feed's exact-length check is separate and unchanged.

Repeated identical values still notify. An unchanged RPM cannot prove an old measurement; a new notification cannot prove a new one. The current feed bypasses this HMI proxy, so this native execution is not a demonstration of our entire upstream path.

The version-matched Jacinto constructor `0x2f41e8` binds property `0xCD0` and vtable `0x567650`. Its named `updateEngineSpeed2Value` callback at `0x1c01ac` only logs; it is not the producer. A separate `engineSpeedValue` callback stores a halfword through `0x1dafa0 → 0x1e65c4`, with getter `0x1e65d4`. That cache observation is not a demonstrated upstream binding to our DSI feed and supplies no acquisition clock. Private evidence retains this boundary rather than promoting it into a producer discovery.

The audit pins exact captured HMI/library hashes and the distinct **package-matched, not live-hash-matched** Jacinto identity. `tools/audit_rpm_source_age.py` refuses unexpected inputs. No firmware bytes were changed or placed in Git.

Original `engine-speed-unplugged.log`, SHA-256 `4d198d1b5724146896c2fe3fede7f24d81bbcedf8d81f739a84085acdb630b9a`, contains 1,196 receipts over approximately 120 seconds and twelve GETs from that probe. Receipt gaps: median **101 ms**, p95 **102 ms**, maximum **145 ms**. More than one second after its last own GET, 1,065 receipts remain, with median 101 ms, p95 102 ms and maximum 142 ms. There are 250 equal adjacent values.

This establishes delivery in that window, **not the ECU sampling period or GET refresh behavior**. Other clients' requests and an independent source clock are absent. Continuing replies could include subscriptions/forwarded traffic or activity caused by other clients. Idle diagnostic comparisons do not establish dynamic source delay. The unresolved boundary is the actual upstream measurement/filter/cache timing and whether a GET obtains newer data. Retained evidence does not justify a numeric acquisition-age claim.

## Expanded offline timing results

The real feed, worker, renderer and serializer run against a modeled DSI source and loopback graphics peer. A known source clock defines threshold crossings. Complete RPM pixel regions identify the consumed sample; shift pixels identify cue state. Every complete ON window stays in the denominator, including misses. An old high frame cannot satisfy a later crossing. First-frame OFF is tracked separately. Percentiles use **nearest rank**, so small samples cannot hide their largest delay.

The 5 ms FAST worker is unchanged from the preceding turn. Eight-second segments preserve complete correlation within the existing bounded journal. No journal size, freshness, threshold, hysteresis, factory priority or resource/ACK check was weakened.

| Disclosed fixture | Complete crossings | p95 | Maximum | Target met |
| --- | ---: | ---: | ---: | --- |
| Responsive source, steady; four segments |44|13.53 ms|15.72 ms|Within fixture |
| Responsive source, flash; four segments |44|14.53 ms|22.70 ms|Within fixture |
| 10 ms source cache, flash; two segments |22|20.22 ms|20.56 ms|Within fixture |
| 20 ms source cache, flash; two segments |22|29.62 ms|34.16 ms|No: p95 |
| 100 ms source cache, flash |11|109.72 ms|109.72 ms|No |
| 2 ms added processing per graphics RPC; two segments |22|36.09 ms|36.17 ms|No: p95 |
| 5 ms added processing per graphics RPC |11|69.69 ms|69.69 ms|No |
| 35 ms serial source service |11|172.99 ms|172.99 ms|No |

The first seven cases use modeled 3 ms source service. Cache and graphics-delay controls vary one factor at a time; separate passes do not qualify their combination. Graphics delay applies to **every RPC before processing**, including checks, upload, selection and removal. The measured endpoint is peer selection observation after that delay, not physical visibility. Legacy per-segment field names say `selection_request`; the aggregate names the actual boundary explicitly.

All **187 complete windows** had no misses or first-frame OFF. Cue pixels agreed with the consumed RPM; delayed RPM may disagree with the engine's newer state. Every run completed owned-resource cleanup. Slow/cached results are retained failures of the timing goal, not discarded outliers. Five evidence-accounting tests cover misses, old-frame reuse, first-flash failure, partial windows and percentile tails.

Feed pending/error/detach/wake controls pass. A new control explicitly shows that three matching unsolicited Status notifications can release three pending GET states even without replies to those GETs. With no request token, this is response-progress pacing, **not proof of one physically outstanding GET** under every notification pattern. Native request load remains unqualified. Earlier source-loss and cooperative handoff controls apply to the exact unchanged worker; this turn does not repeat every warning case.

## Native receiver and cleanup

`tests/rpm_native_receiver.py` uses a private copy of all seven unchanged paired008 inputs, the actual fast host worker, modeled source/diagnostics/ignition/admission, and a byte-preserving graphics relay. No receiver patches or debugger calls.

- Steady: **440 worker frames**, 409 complete 230×36 match observations, 18 distinct matched frames.
- Flash: **454 worker frames**, 437 complete match observations, 24 distinct matched frames.
- Both complete HUD and cluster displays returned byte-for-byte to baseline after **each** run; worker cleanup/resource checks passed. All seven receiver-input hashes remained identical.
- A causal audit across all saved observations found 879 complete-frame matches, 42 distinct hashes and no match before its first corresponding selection. That total includes observations outside the two per-run windows. Equal pixels do not identify a fresh source generation.

This proves native content and cleanup, **not 25 ms scanout or 894 visibly distinct frames**. PNG export is asynchronous, interval-limited and may skip intermediate pictures. Host scheduling and emulated hardware differ from the vehicle.

Two failed attempts remain preserved. First, inherited closed standard input caused the emulator to exit before connection. Second, the recorder treated valid zero-bitmap withdrawal as an image lookup, stopped its relay and prevented verified cleanup. The corrected third run retains emulator input and accounts for withdrawal separately. Neither earlier attempt counts as a receiver pass.

## Artifacts and reproduction

Production source and all three experimental QNX artifacts are unchanged from the [previous build/audit](HUD-RPM-TIMING-2026-12-08.md#target-artifacts-and-reproduction). The 5 ms QNX worker remains SHA-256 `26a3bb3262dbd7afea76ccb89f6e2c884a632e529906cd229c652c973bd703c6`. This turn does not repeat that build or claim QNX execution. Host binaries have separate private identities.

```sh
python3 tests/rpm_target_qualification.py --workers /private/fast-final \
  --profile /private/supra-profile.bin --reference /private/reference.bgra \
  --out /private/new-qualification
python3 -m unittest discover -s tests -p test_rpm_timing_evidence.py -v
python3 tests/rpm_native_receiver.py --workspace /private/project-root \
  --worker /private/fast-final/worker-5 --out /private/new-native-run
python3 tools/audit_rpm_source_age.py --workspace /private/project-root \
  --out /private/new-source-audit
```

The source audit requires the retained analysis environment's Unicorn/ELF/Capstone packages. The native test reuses pinned emulator inputs/tools. Network fixtures run serially and only on loopback. New output directories refuse overwrite. These commands do not install or contact the car.

## Next car-session decision

Offline functional qualification is finished. The fast candidate is available **for separately authorized measurement**, not yet a qualified replacement for installed 2.0. The useful next task is source/transport timing, not another menu install:

1. Preserve current logs and verify installed identity. Keep rollback and permanent startup intact. Do not run competing experimental RPM clients and label their combined traffic as one client's replies.
2. Compare bounded current/experimental cadence windows, recording requests and full RPM Status fields/timestamps. Separate request count, receipt spacing, numeric changes, unsolicited activity, source loss and target load. Faster equal-valued replies alone do not prove fresher measurements.
3. Correlate receipt, upload, selection ACK and physical light onset on a common clock basis. Include camera quantization/synchronization uncertainty in the bound; a slow or unsynchronized video cannot establish 25/50 ms. Check steady onset and first flash separately.
4. Engine-to-visible qualification additionally requires an **independently qualified RPM/source-time reference or proven native source timing contract**. Callback timestamps and cluster numerals do not provide that automatically. If unavailable, report receipt-to-visible timing and leave acquisition age unknown.

No new car experiment was executed or authorized here. That source-age prerequisite remains unresolved. Faster redraw cannot recover state that has not arrived. No guessed acquisition clock, predictive threshold or stale-value freshness extension was added.

## Recovery checkpoint

Engineering commit `c1645c062831d3fc837785ad0f1302f137117dca` is pushed on `v2-ux`. Private archive `Supra-RPM-Source-Age-20261208-Private.zip` contains the incremental bundle, original receipt log, ordered fixture records, failed rehearsals, native screenshots, input identities and reused experimental host/target artifacts. It is 4,716,415 bytes, SHA-256 `59b38d08dba004d9aed2dcfeee9176820be4c0d9f73b39175f6a2706c8614ccd`. Drive reports owner-only permissions and matching checksums; full downloaded readback and all 301 manifest entries passed. Verification is retained in `outputs/rpm-source-age-recovery-20261208/drive-readback.json`.

Disposable emulator clones are excluded from the archive; their unchanged firmware identities and original dependency paths are retained. This checkpoint text follows the archived engineering commit. All 68 checked production candidate inputs match the previous build; `main`, V4 and the release tag remain unchanged. Untracked menu research remains untouched.
