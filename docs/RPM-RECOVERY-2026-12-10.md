# RPM failure classification and bounded recovery — 10 December 2026

The next stabilization pair is implemented, tested offline and packaged with exact
rollback to installed public2.1.1. The installed car, settings, permanent startup,
original inputs and held Ramp kit were not changed. This is internal2.4.3-stability /
public2.1.2-candidate, not a published release or road-qualified fix.

## What the retained records actually establish

Reanalysis verified all278 original output hashes. The five morning stale-RPM exits
are **not five proven missing replies**:

| Chicago time | Original record | Code path |
| --- | --- | --- |
|07:50:24|`00065.stdout:34`, `rpm_transport:factory feed stale`|No eligible latest factory sample before the source deadline|
|07:54:55|`00065.stdout:137`, `RPM stale`|The particular sample used by the display transaction failed its age check|
|07:55:21|`00065.stdout:155`, `RPM stale`|Same display sample-age check|
|07:55:43|`00065.stdout:169`, `RPM stale`|Same display sample-age check|
|08:03:48|`00065.stdout:337`, `RPM stale`|Same display sample-age check|

All five cleared resources and exited normally with the documented failure code.
The roughly07:30 event remains outside retained detailed coverage. The installed
worker did not record the native send, pending-request, latest-cache and render-stage
state together. Consequently the original records cannot identify which service,
callback or scheduling delay caused the first expiry, nor prove that callbacks
stopped for the other four. Later-boot fault snapshots remain separate evidence.

`tools/analyze_stability_logs.py` now labels the two paths independently, preserving
original physical-line provenance and hash checks. The first exploratory
`original-rpm-correlation.json` is retained privately but superseded: it selected
only `rpm_transport` reasons and an overbroad text scan included binary/configuration
strings. Those matches are not evidence of live DSI errors. Use `original-analysis.json`
and this report instead.

## Actual code path and correction

The production feed accepts EngineSpeed2 through its registered DSI callback and
records local receipt time. Polling sends a Get after at least10ms when no response
is pending. A missing matching Status leaves that pending state set; the code
intentionally avoids queuing another ambiguous Get. Status carries no request nonce,
so matching unsolicited or late Status cannot be distinguished from a reply.

The worker withholds stale RPM/shift data, cleans up its owned resources and exits.
The supervisor waits for process termination and a valid, clean terminal result
before reconsidering startup. Previously the first input-recovery cooldown was1s.
It is now250ms **only** for `rpm_transport:factory feed stale` after at least one
rendered frame. Subsequent attempts retain2s,4s,30s backoff;30s of worker operation
resets the attempt count as before. Cold/no-frame failures and display-age failures
retain the previous first delay. Factory admission, dashboard preference, STOP,
foreign activity, unknown monitor state, resource ownership and fault evidence
remain gates. Failed cleanup never authorizes restart.

This improves application recovery; it does not repair an identified ECU/service
fault. No timeout clears pending ownership inside the original stream. No new
native client reset API or service restart was invented. A fresh worker process
recreates the application's own client; the modeled test does not prove native
address reuse or eliminate possible delayed/unsolicited Status on the physical bus.

The exit snapshot now occurs before journal flush and telemetry shutdown. It records:

- The failing stage and frame sample time, plus latest cache validity/time in the
  same feed-lock snapshot as pending/registration state.
- Last valid RPM and any parsed factory callback, request/reply/rejection/reset
  counters, and polling progress.
- Poll-side send function/FBlock, lock-wait start, native-call start/end, in-flight
  state and send result. This covers RPM, sport configuration/values and diagnostic
  sends; it does not claim to instrument every library-internal operation.
- The supervisor's chosen recovery delay/attempt and earliest retry time, retained
  in the independent critical journal.

These additions do no file I/O inside the DSI callback. The300ms frame/source bound,
original timestamps, request validation and receiver ownership rules are unchanged.

## Executed offline controls

`tests/rpm_resident_recovery.py` uses the real production feed, worker and supervisor
as host processes, with a disclosed DSI service boundary and loopback RIC/diagnostic
peers. All seven final cases passed, serially:

| Case | Observed result |
| --- | --- |
|Drop one RPM reply while sport replies continue|Exactly one unanswered RPM Get; pending remains set; clean source-stale exit; fresh worker starts292ms after failure snapshot and renders again|
|Block a sport native send650ms|Snapshot identifies FBlock5/function`0xC7B` in flight, with no pending RPM request; clean source-stale recovery; fresh worker starts279ms after snapshot|
|Delay inactive-image presence reply350ms|Frame is355ms old while latest RPM is13ms old; stage=`inactive_upload`; classified separately and retains1s recovery delay|
|Navigation arrives during retry|No drawing/restart while active; return requires the existing idle/admission sequence|
|STOP during retry|Clean termination; no replacement worker|
|Persistent source silence|250ms/2s/4s/30s planned cooldowns; four bounded attempts; no persistent disable or uncontrolled request queue|
|Lose removal ACK after RPM goes stale|Cleanup remains unverified, supervisor quarantines, no replacement worker|

The279–292ms measurements are host process restart intervals after a failure snapshot,
not total visible outage or vehicle measurements. They include cleanup/process exit
and the250ms cooldown. New source replies and frame-selection records were required;
a new PID alone was insufficient. The lost-reply case also verifies continued sport
callbacks during the RPM gap.

Focused native-feed controls still pass for delayed/malformed/wrong-source replies,
detach and notification behavior. The diagnostic feed's30-transaction ownership,
timeout/isolation and reconnect tests pass. Strict terminal-result/backoff tests
and three original-log analyzer tests pass.

Failed harness attempts are retained: one wrong private profile path, one assertion
before buffered journal flush, one removal fault injected too early, and two upgrade
fixture/setup verification mistakes. The last failure correctly rejected baseline
bytes when the test incorrectly requested candidate verification after rollback.
No production guard was bypassed to make these controls pass.

## Matched package and qualification

This pair includes the earlier [callback/provenance/retention fixes](STABILITY-FIXES-2026-12-10.md).
The supervisor must accompany the worker because the old supervisor does not allocate
the critical journal files. The repaired handoff library and existing menus remain
byte-identical; Ramp's menu and held package are not installed by this candidate.

| Artifact | SHA-256 |
| --- | --- |
|Worker|`f767b8a47e203be9e279ce8a74f139bbba7326d5c80c5405da14b0507295c3d1`|
|Supervisor|`0bbd0f4fbb6ec73f21abbdea448586189ebc5fc31ac383d57c3073fc81c82866`|
|Private upgrade ZIP|`8d4412ee59de92fcdc6bb24e8c1d8c6bcae0a0d4377ffa385da65c04aecc1803`|

Both target artifacts compiled in the isolated retained licensed QNX6.5 SDK using
GCC4.4.2/ARMv7 little-endian. ELF32 ARM and `/usr/lib/ldqnx.so.2` imports were checked
against retained runtime libraries. Static gates pass; neither was executed on QNX
or the vehicle in this turn.

The pinned package passed50 interruptions before/after actual host-file mutations
across upgrade and rollback, using retained owner preferences. Twenty-six protected
paths retained bytes, inode, mode and modification time at every mutation, including
permanent enable, preferences, menus, startup inputs and handoff hook. Both binaries
restore exactly; unexpected worker/supervisor/hook identities and foreign fault
markers are refused before writes. Packaged standalone offline plans work outside
the checkout. All447 existing upgrade regression tests pass. Health/stop, native
library loading and mount state are explicitly modeled in the transaction rehearsal.

The [next-session procedure](NEXT-STABILITY-UPGRADE.md) is ready for review and a
separately authorized connection: logs first, fresh identity/loader checks, matched
pair upgrade, permanent activation, one normal owner restart and short machine/visible
check. It requires no menu replacement, firmware change or five-minute trial.
Target loading and real road recovery remain to be established. No car action has
been taken; public2.1.1 remains the released/installed build.

[Machine-readable evidence](evidence/rpm-recovery-20261210.json) ·
[Selected next package](NEXT-DEPLOYMENT.json)

Private recovery is complete: owner-only Drive archive SHA-256`09c4f28276778cc30fd756a7d9fa77ba9d0429119356fa420fa3a07af11e86f4`, 8497396bytes. The downloaded archive and all607manifest members matched. [Verified recovery receipt](evidence/rpm-recovery-backup-20261210.json).
