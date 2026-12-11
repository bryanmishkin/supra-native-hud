# Fresh-cache and display-read recovery — 11 December 2026

**Internal 2.4.6-rpm-display is prepared, built and qualified offline against the installed 2.4.5-recovery-menu pair.** The fresh-cache rejection is corrected. A late, exactly correlated read-only display response can now lead to verified cleanup and a supervised restart instead of unconditional quarantine. A permanently missing response or ambiguous drawing write still cannot establish clean ownership and remains quarantined.

Installed software, settings, permanent startup, menus, original receiver inputs and the physical car are unchanged. Public 2.1.1 remains unchanged. This candidate retains the diagnostic recovery, organized My Vehicle menus and Ramp gear already installed in 2.4.5. Separate factory-feed alignment and V4 research were not merged.

## What changed

The [incident analysis](PICKUP-INCIDENT-ANALYSIS-2026-12-11.md) identified two different boundaries. One earlier RPM exit rejected the previous sample's expired deadline before examining an already-fresh cache. The final pickup failure at 17:13:47 Chicago was a 500 ms read-query deadline while the latest RPM receipt was only 6 ms old. Its old log cannot determine whether a matching reply eventually arrived.

`rpmSample` now checks the current cache before applying the previous receipt deadline. The same validity, ordering, future-time and 200 ms eligibility checks apply; accepted data retains its original receipt timestamp. STOP and factory handoff are checked first. Stale data does not gain a new timestamp or a longer freshness allowance.

The display change qualifies only the fully sent presence query for one of our two owned bitmap IDs, during normal drawing. After its original 500 ms deadline, the reader may use one additional 250 ms window to finish that exact reply on the same connection. Partial header/body bytes and offsets are retained. Existing header, sequence, status and boolean-body validation must all pass. There is no resend, reconnect or replay of an uncertain write.

After a valid late reply, the worker exits through normal owned-resource cleanup; it does not display the delayed frame. Only a successful terminal cleanup record permits a new worker. The first cooldown is 250 ms, then the existing repeated-failure backoff applies. Factory admission, disable and STOP still control restarting. A timeout during upload, selection, removal or cleanup receives no new drain allowance. Missing, malformed and mismatched replies retain the existing protection against unknown cleanup.

The critical journal now records display phase, request identity, sent/expected bytes, partial receive progress and monotonic times. The recorded `errno` is a snapshot at the exception boundary; semantic failures and deadlines need not have a meaningful system-call errno. Request and completed-ACK records also carry timestamps. This distinguishes a late header, a partial reply and no completed response in the next incident without asserting which happened in the old incident.

## Executed checks

| Check | Result and scope |
| --- | --- |
| Literal production cache function | 11 cases passed: fresh cache after the old 300 ms deadline, accepted 200 ms boundary, stale/invalid/future/backward rejection, STOP and handoff priority |
| Actual production display client | 14 socket-pair cases passed: fragmented header/body, cookies, same-stream alignment, lost/invalid replies, EOF, write/cleanup refusal; no replay |
| Actual host worker interleavings | 6 cases passed: cooperative handoff and STOP during draining cleanly release; lost/bad reply, uncertain write and passive factory activity refuse unsafe cleanup |
| Matched-feature host supervisor/worker | 10 cases passed, including 3 late-read forms, admission/STOP during restart, existing RPM lost-reply/blocked-send recovery and quarantine after uncertain cleanup |
| Diagnostic regression | 3 cases passed: missing reply recovers through a new process; late reply drains without needless restart; unselected fields create no diagnostic recovery demand |
| Native stock paired receiver | 4 runs passed: delayed real header/body replies and subsequent steady/flash runs, with complete bitmap comparisons and exact restoration of both complete displays |
| Actual packaged upgrade/rollback | 54 interrupted transactions passed; 26 protected files, eight preference files/absences and permanent enable preserved; wrong identity and foreign fault refused |
| Existing upgrade regressions | 472 tests passed |

The native-receiver delay relay waits for an actual receiver response and delays delivery of its header or body; it does not fabricate acceptance. The two fault runs produced 133/140 selected frames and 141/177 complete matching observations. Subsequent steady/flash runs produced 425/436 frames and 467/463 matching observations. All four restored the complete HUD and cluster images exactly, with original receiver inputs unchanged. Native receiver restoration and host supervisor automatic restart are separately executed layers, not one full head-unit boot.

For the three uncomplicated supervisor late-read cases, new-worker startup occurred 285–292 ms after the exit snapshot. A factory hold postponed restart; STOP prevented it. The native sender, upstream factory provider and physical display are not modeled by these host process results.

## Fast RPM and shift response

The fast feed, 10 ms minimum request spacing, callback wakeups and first-on flash behavior are unchanged. There is no notification-only substitution or new optional polling. The current source was measured in two eight-second steady runs and two eight-second flash runs using the existing host benchmark, a disclosed fresh-source/3 ms service fixture and the actual production worker.

| Mode | Crossings | Median | p95 | Maximum | Missed / first flash off |
| --- | ---: | ---: | ---: | ---: | ---: |
| Steady | 22 | 12.257 ms | 17.038 ms | 17.181 ms | 0 / 0 |
| Flash | 22 | 10.526 ms | 19.042 ms | 20.501 ms | 0 / 0 |

There were 2,289 exact RPM pixel-region matches and successful cleanup throughout. These values measure modeled source crossing to host peer selection. They meet the offline 25 ms target and 50 ms limit, but do not establish engine acquisition age or optical windshield response. The separate native receiver screenshots are not scanout measurements. A broken display connection can still delay withdrawal/recovery; these normal-operation timing results do not claim sub-50 ms fault recovery. Optional native-send isolation remains a separate documented problem.

## Target and upgrade identity

Both artifacts were compiled using the retained licensed QNX 6.5 SDK, GCC 4.4.2 `gcc_ntoarmv7le_gpp`, C++98/O2 and warnings as errors, in an isolated network-disabled container. Both use ARM32 little-endian executables and `/usr/lib/ldqnx.so.2`. All captured dependency-name and strong-import checks passed. No target execution occurred this turn.

| Component | Candidate SHA-256 | Exact installed rollback SHA-256 |
| --- | --- | --- |
| Supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` | `12249170fc4dee37683d01040fccb6ea4011fdf5df4e5e71354ca594b9d8849c` |
| Worker | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` | `757be76a0e3806a83a0627e2fb9c36391ef2e1d4ab6bb533bd2d0fd40a19d9a0` |

Private package: `outputs/rpm-display-recovery-20261211/upgrade-kit.zip`, 909,914 bytes, SHA-256 `edafd25e17cfa59e4f072b0ad3406ca3ac4d9221a9a66f78adcf9531ca7337b3`. Its manifest is `886fb4ced588b082e3376ab3b213c5a30fb3bfa12a23fd0dff77feffbaa18a14`.

The upgrade changes only this pair. Its menu companion verifies the exact organized menu read-only, in both directions. All eight preferences, absent preferences, permanent enable and repaired handoff library remain protected. Both versions understand every currently installed style. The rehearsal uses the owner's retained final 11 December preferences, including style 6; the next authorized session must read current values again.

Use the [short next-car handoff](NEXT-RPM-DISPLAY-UPGRADE-2026-12-11.md) and [selected package](NEXT-DEPLOYMENT.json): logs first, exact baseline, staged existing loader/self-checks, clean pair-only upgrade with permanent activation, one normal restart. No extended stability trial, menu reinstall or startup edit is part of this correction.

## Reproduction and retained failures

The added tests are `test_rpm_cache_deadline.py`, `test_display_read_recovery.cpp`, `display_recovery_worker.py` and `display_recovery_server.py`. Existing `rpm_resident_recovery.py`, `rpm_native_receiver.py`, `rpm_refresh_benchmark.py` and `rehearse_stability_package.py` provide the other controls. Exact commands, source hashes, compiler output, original test records, pixels, package readback and failure output are retained privately under `outputs/rpm-display-recovery-20261211`. Firmware/profile bytes and binaries stay outside Git.

Four initial fixture failures are retained: a short Ramp run did not satisfy the generic five-distinct-pixel-state assertion; one test compared different monotonic clock origins; the first package rehearsal lacked its preference input; and the first host supervisor omitted feature flags needed to forward selected fields. The last issue was caught by the unselected-diagnostic control. The target build always contained the complete flags. Corrected, matched host process and diagnostic suites were rerun in full. The successful receiver test retained the original distinct-frame criterion and used the numerical timing view with a longer pre-fault window. No production ownership or admission guard was relaxed to satisfy a test.

[Sanitized results and exact evidence hashes](evidence/rpm-display-recovery-20261211.json) · [Verified private recovery](evidence/rpm-display-private-recovery-20261211.json). Engineering commit `e04b746409422de748e760219607b7271c5044c9` is pushed on `v2-ux`. The owner-only Drive archive was downloaded again and verified against its SHA-256 and all 1,348 manifested members. This is a prepared application correction, not proof that the pickup incident's permanently missing-reply case is solved or that road endurance is established.
