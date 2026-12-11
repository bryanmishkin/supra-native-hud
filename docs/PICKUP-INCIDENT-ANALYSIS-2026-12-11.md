# Pickup-incident log analysis — 11 December 2026

**The permanent disappearance at 17:13:47 Chicago was a display-I/O deadline followed by intentional persistent quarantine. RPM was still arriving.** Earlier row interruptions include five obsolete-frame age rejections and one source-reader expiry with fresh cache data visible at the exit snapshot. A literal-production-function host test reproduces a specific source-reader bug: an expired deadline derived from the previous sample can reject before examining a fresh current cache.

The car is disconnected. Internal 2.4.5-recovery-menu remains installed exactly as verified. This analysis changes only the offline analyzer, evidence and documentation. It does not install a further fix or establish that 2.4.5 solves the newly recovered display timeout.

## Coverage and provenance

All 346 raw stdout/stderr files were reverified against the original 173-read manifest. Sixteen retained resident generations 11–26 were inventoried. Older boot records with the 2000 fallback clock are not treated as reliable wall-clock drive starts.

Generation 26 is the pickup session. Its critical journal spans **16:28:18–17:13:47**, contains 426 records and a contiguous worker-exit sequence 1–31. It retains no critical rotation marker and reports zero drops. Its detail journal starts only at **16:51:21** after rotation. Thus critical exit accounting survives earlier than per-read detail; these two overlapping streams are counted separately. Zero reported drops does not prove every diagnostic poll or frame was logged. No synchronized display video or incident TCP capture survives this collection.

| Recorded worker exit | Count | Cleanup |
| --- | ---: | --- |
| Factory-requested handoff |22|Confirmed |
| Factory admission denied |2|Confirmed; zero frames |
| Display frame's RPM sample too old |5|Confirmed; bounded recovery scheduled |
| Source-reader deadline rejected |1|Confirmed; bounded recovery scheduled |
| Display I/O deadline |1|Unverified; persistent quarantine |

All 31 are normal exit codes 0 or 2 with no termination signal recorded. “Crash” describes the owner's experience; the terminal evidence is a handled error and deliberate lockout, not a demonstrated memory crash. Factory requests include HMI/radio as well as navigation; the common `factory_navigation_request` reason does not identify which factory UI the owner saw.

## The shutdown that never returned

At 17:13:47, the last journaled call is request 21621, method 2, 25 bytes, at `inactive_upload`. The preceding frame selected successfully and completed old-resource removal. Method2 here checks whether the next inactive bitmap slot is occupied, **before uploading the next image**. There is no completed correlated acknowledgment for 21621 in the retained tail.

`Ric::call` starts a 500 ms deadline covering serialization, sending and response reception. Every exception marks the connection uncertain. The exit snapshot is 502 ms after the frame sample, but the newest valid RPM receipt is only 6 ms old, no RPM reply is pending, and the recorded poll sender is not in flight. The final diagnostic reader reports 587 cycles and zero failures for that worker. The last factory withdrawal record precedes the terminal fault by about 119 seconds; the terminal flags do not report factory activity or monitor loss.

The uncertain-connection path deliberately avoids cleanup commands against potentially shared factory state. It reports `cleanup_verified=false`; the supervisor writes `worker cleanup unverified` and a persistent disable. This explains why an ordinary new drive did not restore the performance row. Today's installation archived the exact fault only after independent current process/resource-absence checks; it did not rewrite the past cleanup outcome.

**What is still unknown:** the request entry is written before sending. The logs do not record send-byte completion, which receive phase stalled, partial response bytes, or peer TCP state at the deadline. We cannot conclude that the receiver received the request and simply ignored it. The 500 ms timeout is established; the lower-level cause is not.

The final retained tail contains 40 successful selections before failure: receipt-to-selection-ACK median 12 ms, p95 16 ms, maximum 26 ms. This short surviving tail is not whole-drive performance, engine acquisition age or visible-display latency. It shows why slowing the normal RPM path is an inappropriate response to an isolated long failure.

## Earlier flickers: current RPM versus the frame being drawn

| Time, Chicago | Failing stage | Frame age at snapshot | Newest RPM receipt age |
| --- | --- | ---: | ---: |
|16:47:33|Render|360ms|10ms|
|16:47:35|Render|364ms|5ms|
|16:48:21|Render|407ms|2ms|
|16:56:23|Inactive upload|508ms|3ms|
|16:56:37|Selection acknowledgment|318ms|9ms|
|17:11:33|Source reader|357ms|4ms|

These snapshots distinguish aging work from a dead source. They do not prove uninterrupted callback delivery during the preceding interval. The `render` stage includes preferences, source snapshots, logging, rasterization and encoding, plus scheduling/lock delays; its name is not a measurement of CPU rasterization time.

A concrete source-reader defect is independently reproducible. `rpmSample` computes `previous_sample_time + 300ms`, then checks that deadline **before** reading the current cache. A slow prior cycle can therefore produce `rpm_transport:factory feed stale` even when a fresh valid value is already available.

The host characterization executes the literal extracted production function, with a synthetic clock/cache and inert monitor:

| Gap after previous sample | New cache | Outcome |
| --- | --- | --- |
|299ms|Fresh|Accepted; one cache read |
|300ms|Fresh|Rejected; zero cache reads |
|357ms|Fresh|Rejected; zero cache reads |
|250ms|Still stale|Rejected after bounded waiting |

The function SHA-256 is `a694e4d157984d9ce882d318f5ae436fc42324fdada6820a060575b083eb6206`, identical in the historical 2.4.4 source, prepared 2.4.5 source and current checkout. This proves a decision defect and a plausible explanation for the 17:11:33 event; the snapshot occurs after the decision, so it cannot reconstruct the exact cache arrival relative to that decision. No production fix was applied during this analysis.

## Boost and gear are separate findings

At 16:29:08 a pressure read hit `factory_reply_deadline` with no callback recorded. At 16:33:01 the same reader stopped for a factory handoff with recovery still pending and no newer success: **233.424 seconds** after the first recorded outage. This is the abandoned-request failure mode targeted by the diagnostic process recovery installed today. The logs do not retrospectively turn that old failure into a passed target recovery test.

At 16:50:01–16:50:11, factory refusals caused a 10.754-second shared diagnostic outage before a reply recovered. Four other short diagnostic outages recovered in 186–198 ms; their completed pressure-pair recovery can occur later. Factory refusal and an abandoned reply are different cases. The installed stuck-reply recovery should not be described as a demonstrated fix for every refusal or transient blank.

The retained detailed gear events include 159 display-valid entries, one read failure, and 62 successful replies rejected by the verified display mapping: raw 0x03 (22), 0x02 (19), 0x01 (12), 0x04 (8), 0x08 (1). The release accepts the car-verified neutral 0x0C, reverse 0xC0 and confirmed forward-gear patterns. Other neutral/gate patterns and unconfirmed positions are deliberately unavailable. These event counts are changes/periodic summaries, not every poll or displayed frame. No synchronized cluster observation establishes whether the additional patterns should be shown. Preserve that distinction instead of treating all dashes as a broken diagnostic connection or broadly enabling unqualified gear values.

## Applying the factory findings without timing regression

- **Cache/observer lifecycle:** always inspect the latest valid cache before deciding acquisition has failed. Keep its original receipt timestamp and reject genuinely stale data. This is directly relevant to the reproduced source-reader defect.
- **Frame freshness:** when a frame becomes obsolete before selection, investigate discarding/rebuilding it from fresh data while preserving owned-resource accounting. Qualify the after-selection case separately. Do not relax the 300 ms eligibility rule or present an old shift cue as fresh.
- **Optional demand and sending:** subscribe/poll only needed sport properties and bound unanswered work. Actual send isolation remains valuable, but the prior 650 ms blocked-send fixture is not proof of this pickup terminal fault. A second thread behind the same native sender lock is insufficient.
- **Diagnostic ownership:** boost/gear still use the single diagnostic request/reply owner. Notification renewal for ordinary properties is not a diagnostic cancellation protocol. Preserve late-reply attribution and the clean-recovery rules.
- **Display ownership:** the final failure is a separate graphics transaction. First record precise per-call monotonic times, send/receive progress, operation class and completed reply correlation. Then test whether a read-only presence-check timeout can support bounded revalidation under current factory ownership. Do not automatically reconnect/replay uncertain image mutations or clear quarantine.

Fast RPM and immediate shift onset remain acceptance requirements: retain the 25 ms target and 50 ms spike ceiling as goals requiring measurement, preserve stale-data suppression, and qualify source age separately from receipt-to-ACK time. A roughly 100 ms notification stream is not automatically an acceptable replacement. Factory cache/validity patterns can improve lifecycle handling without adopting a slower cadence. Keep the existing fast request pacing and callback wakeups as the comparison baseline. Check threshold-to-first-shift-cue behavior in both steady and flash modes; the initial cue must not wait for a later flash phase. Optional metrics and recovery must be included in timing tests rather than benchmarked only when idle.

## Reproduction and next work

The updated `tools/analyze_stability_logs.py` now includes the separate critical stream and no longer labels a source-reader timeout as proven cache loss. Four evidence-fidelity tests pass, covering hashes, partial records, rotation, refusal to overwrite and separation of critical/detail counts. The original analysis output is retained beside the corrected output. The generated literal-function fixture, compiler version/source hashes and all four outcomes remain in private evidence.

Next engineering priorities are the fresh-cache-before-expiry correction, obsolete-frame handling with precise stage timings, and read-only display-timeout recovery qualification. Preserve the installed build until separately authorized. Do not lower RPM cadence, extend stale-data eligibility, or promote uncertain receiver ownership into automatic recovery to hide the symptoms.

[Installation](RECOVERY-MENU-INSTALLED-2026-12-11.md) · [Sanitized findings](evidence/pickup-incident-analysis-20261211.json)

Private recovery is complete: the exact installation/rollback package, original collected logs, failed controls, analysis fixtures and incremental engineering bundle are stored owner-only in Drive. The two archive parts were downloaded and reassembled; all 1,890 member hashes and the complete ZIP hash matched. [Recovery receipt](evidence/recovery-menu-private-recovery-20261211.json).
