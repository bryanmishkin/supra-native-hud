# Morning stability analysis — 10 December 2026

The retrieved evidence separates intermittent diagnostic failures from whole-row exits. It supports concrete boost timing/provenance corrections and further RPM recovery work. It does **not** recover the roughly 7:30 a.m. whole-row disappearance or prove that every factory handoff was unnecessary. This turn changed analysis/tests/documentation only; no production component, installed HUD, preferences, startup file or held Ramp kit changed.

## Evidence and coverage

All times below are America/Chicago. Input is the original [logs-only collection](STABILITY-LOG-COLLECTION-2026-12-10.md), manifest SHA-256 `67f2022acfa7331130909f17daade06d3bf61b0a2947538a3d6cd25504de1753`. The analyzer independently verifies all278 raw stdout/stderr hashes before interpretation. See [sanitized findings](evidence/stability-analysis-20261210.json); original bytes and detailed derived outputs remain private.

[Verified private recovery](evidence/stability-analysis-recovery-20261210.json) retains the original collection, authoritative analysis, superseded intermediate analysis, compiled host characterizations, source identities and incremental engineering bundle. The owner-only Drive archive was downloaded and all361 member identities rechecked.

| Evidence | Actual retained scope |
| --- | --- |
| Morning session, generation22 | Start metadata07:31:21. Detailed trip events07:48:57–08:07:33. Two rotation markers explicitly report discarded older segments. First retained exit is worker start20. |
| Separate persistent boost journals | Both rotations retained. Within the owner's approximate07:30–08:05 window, first failure/recovery07:31:57; later events survive independently of the trip ring. |
| Whole-row evidence in the owner window | Fourteen retained worker exits:8 factory handoffs,5 RPM-staleness exits,1 admission denial. All report clean cleanup and no termination signal. These are worker exits, not evidence of segmentation faults or head-unit crashes. |
| Whole retained morning session | Fifteen exits, including a ninth factory handoff08:07:33 outside the reported drive. Session terminal records factory transport closed with cleanup proven. Do not assign that terminal to a mid-drive crash. |
| Later generation23 | Starts08:12:22, retained to08:49:21. Keep separate from the morning drive. Includes four bitmap-pool refusal/retry exits and later RPM fault snapshots. |
| Earlier crash snapshots | The immutable first fault dates18November. Four recent snapshots belong to the later10December boot. None establishes the approximately07:30 whole-row event. |

The trip logs report zero dropped records and zero malformed lines. That does not undo rotation. Reads were sequential, not an atomic snapshot. There is no synchronized morning display video. Failure-to-recovery intervals below are acquisition-log intervals, **not measured durations of visible dashes or a blank row**.

## Boost: demonstrated defects and recovery amplification

The two persistent journals contain51 morning-window event records:26 factory wait/unavailability failures,9 Ethernet connection-completion failures,4 late-validation failures, and12 recoveries. Records can be coalesced; these are not counts of every failed request. Do not add mirrored trip events to these totals.

Three longer retained failure-to-recovery intervals stand out:

| First failure → recovery | Interval | What is established |
| --- | --- | --- |
| 07:35:59 →07:36:32 | 33,593ms | Alternating factory wait failures and refused Ethernet fallback attempts; shared retry delay reaches2,000ms. |
| 07:42:00 →07:42:11 | 10,583ms | Repeated factory failures; several return after39–51ms. The generic failure string cannot distinguish refusal, loss, expired queue or unavailability. |
| 07:45:34 →07:45:44 | 10,679ms | Another repeated factory failure episode, then a valid factory recovery. |

This is not evidence that successful factory acquisition needs an ENET cable. It shows failure recovery still falls back to an Ethernet path that is unavailable in the road recording, and both routes share a backoff clock. It also does not establish why each factory transaction failed: the logs merge distinct native outcomes into one string.

### A. Callback time is lost before validation — reproduced

`FactoryDiagnosticState::consume()` admits a matching response only before its absolute deadline. It stores payload bytes but no callback-receive timestamp. `factoryDiagnosticRead()` returns a completed payload before checking the caller's current time. `pressureRead()` then stamps `received=now()` on the reader thread and applies another100ms check.

A timely callback can therefore become `response_late` solely because the reader resumes later. The production-state offline characterization accepts a callback at99ms, rejects its identical bytes when caller validation occurs at105ms, and accepts them using99ms while retaining the original request timestamp. Truly late105ms and wrong-source responses remain rejected; abandoned transactions still block reuse until their matching final response drains.

Morning logs record this precise `factory_validate/response_late` outcome at07:43:05,07:44:25,07:50:29 and07:55:33, with caller elapsed values102,107,105 and104ms. Across all retained10December persistent events there are seven such failures. Callback timestamps were not recorded, so their individual callback-to-caller delays cannot be measured retroactively.

**Correction:** carry request, queue/send, native receive and caller-return times through the existing result contract. Validate response arrival using native receive time; retain original request age for display freshness. Apply the same provenance to manual gear and selected metrics. This does not justify increasing freshness limits or accepting genuinely late responses.

### B. Cached sample transport is replaced by current availability — reproduced

`AsyncBoost` sets `value.factoryDiagnostics=connection.useFactory()` after `BoostReader::sample()`, including when it returns an old complete pair. `useFactory()` is false while a native transaction is queued/waiting. Display freshness uses400ms for factory samples and300ms otherwise. Thus a retained factory sample can acquire an Ethernet lifetime merely because the current route is temporarily busy.

The actual `HudCore` characterization shows an identical350ms-old pair visible under the factory flag and hidden under the other flag. It is hidden at401ms in both cases. This proves the code-level amplification mechanism, not its exact number of visible car blinks; the acquisition-route flag was not journaled alongside each morning selection.

**Correction:** keep acquisition transport/generation and timestamps with each accepted sample/pair. Route availability controls the next acquisition, not the provenance of cached data. Preserve rejection of stale pairs and excessive pair skew.

### C. Failure recovery needs outcome and route separation

The shared recovery clock progresses100/250/500/1,000/2,000ms. Even a single avoidable late-validation failure plus reacquisition can expire the old pair: the four morning late-validation episodes recover253–269ms after failure, when the old absolute sample is562–714ms old. Existing stale-display logic then correctly withholds that old pair.

**Correction:** distinguish native busy/draining, true deadline, refusal, disconnected/poisoned provider, send failure and malformed response. Avoid treating temporary busy/draining as permission to attempt an unavailable Ethernet route and amplify the factory retry delay. Keep the single diagnostic owner, bounded retries, original timestamps and late-reply drain rules. Do not clear outstanding ownership or poisoning simply to resume polling: the existing protocol lacks a transaction nonce.

The initial39–51ms factory failures need these distinctions before attributing them to a deadline or claiming they are fixed. A modeled successful response would not resolve that missing vehicle evidence.

## Whole row: stale RPM and factory handoffs are separate

The [follow-up classification](RPM-RECOVERY-2026-12-10.md) distinguishes one factory-cache expiry from four display-frame age failures; the latter do not prove missing callbacks. The surviving morning journal records RPM exits at07:50:24,07:54:55,07:55:21,07:55:43 and08:03:48. Cleanup succeeded and later workers ran. This explains a class of disappearance/return events without implying the factory speed display failed.

The production fast-RPM loop intentionally permits one pending Get and waits for a matching Status before sending another. There is no pending timeout; one missing response/notification can keep `pendingRpm` set until detach/reset or a later matching Status. The existing native-feed fixture, rerun with production10ms spacing, confirms exactly one request across350ms of silence, continued suppression, and recovery when a matching response arrives. The worker's300ms stale-source guard then causes a clean exit/restart. That is an intentional anti-backlog tradeoff, now a concrete recovery weakness to address—not proof that each road exit involved a lost request.

**Next correction/qualification:** add compact pending/send/last-callback/registration state to stale exits, then qualify bounded recovery of the application's own feed without accumulating requests or treating delayed old replies as fresh. Retain stale RPM/shift-light suppression and factory priority. Do not “fix” this by increasing the stale threshold or repeatedly clearing `pendingRpm` on a timer without testing delayed responses.

Later-boot snapshots corroborate stale-input gaps: last selected sample ages405,411 and533ms at snapshot creation. Their last successful selection latencies were33,40 and35ms respectively. One retained tail also contains an earlier185ms selection ACK; the logs do not establish whether scheduling, transport or rendering caused that delay. These later snapshots cannot be substituted for the missing morning exit details or an end-to-end timing benchmark.

The eight morning `factory_navigation_request` exits use a generic handoff label; it covers radio/factory activity as well as navigation. The retained morning evidence does not preserve each causal packet or decision. Preserve factory priority. Add a compact reason record containing service/method, lease generation, background classification and actual activity transition so legitimate handoffs can be separated from unnecessary withdrawals. The one admission denial at08:00:23 likewise needs correlation, not relaxed ownership checks.

Four later bitmap-pool refusals had zero rendered frames and clean cleanup. Existing retry protected resource ownership. There is no evidence authorizing theft/overwrite of those factory-owned IDs.

## Retention correction

Sixteen session slots are present, but each session retains only two256KiB segments. In generation22's surviving data, canonical compact serialization still spends138,254bytes on217 gear events and98,085bytes on104 healthy boost samples;15 worker exits consume27,260bytes, including repeated loader-output tails. This volume displaced the early morning context. Persistent boost logs rescued some early diagnostic failures, not full-row history.

**Correction:** retain a compact critical-event journal independently of verbose sample detail; record transitions/counts instead of repeatedly copying static fields and loader preambles. Keep bounded budgets, free-space reserve, explicit rotation/drop reporting and original wall/monotonic correlation. Select retention targets from measured event rates. More slots alone would not recover the beginning of this drive.

## Offline validation and next build scope

- `tools/analyze_stability_logs.py`: original-file hash verification, separate journals, physical-line provenance, complete-line parsing, explicit coverage, output overwrite refusal. Three focused tests cover both actual rotation filenames, cross-segment failure/recovery, malformed/partial lines, tamper rejection and no overwrite.
- `tests/characterize_stability_20261210.cpp`: production state/conversion/core with disclosed time/message boundaries; reproduces timing and cached-route issues and checks true-late, wrong-source, drain ownership, hard freshness and backoff controls.
- Existing `test_fast_factory_rpm.cpp`: actual feed poll/callback with a recording DSI boundary,10ms spacing; missing reply, valid/invalid reply, detach and notification controls passed.
- Existing `test_factory_diagnostics.cpp`: actual native-feed state with disclosed DSI responses;30 replies, timeout isolation, disconnect and poisoned reconnect controls passed.

These are host execution results, not QNX/vehicle validation. Core timing/state source files are unchanged from tag `v2.1.0`; the pending Ramp change to selected-layout acquisition is not a stability fix. Characterization assertions intentionally describe current defects and must become regression assertions when implementation changes.

Prioritize A/B and recovery outcome separation, then bounded RPM recovery plus handoff-cause/critical-log retention. Keep Ramp on hold until that worker is qualified. No new build, deployment, settings change or road-stability claim is made by this analysis.

Reproduce the analysis with an existing private collection and a new output filename:

```sh
python3 tools/analyze_stability_logs.py COLLECTION_DIRECTORY NEW_OUTPUT.json \
  --start 2026-12-10T07:30:00-06:00 --end 2026-12-10T08:05:01-06:00
python3 tests/test_stability_log_analysis.py
c++ -std=c++98 -Wall -Wextra -Werror -Isrc -Ivendor/nbt/src \
  src/hud_core.cpp tests/characterize_stability_20261210.cpp -o NEW_CHARACTERIZATION_BINARY
./NEW_CHARACTERIZATION_BINARY
```
