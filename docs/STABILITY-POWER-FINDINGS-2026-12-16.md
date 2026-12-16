# Crash evidence, recovery hardening and battery investigation — 16 December

Two offline corrections are implemented and built: bounded completion/evidence
reading without C++ stream construction, and HP/TQ acquisition only when the
visible layout needs it. Boost diagnostics also avoid stream construction.
Installed **2.4.6-frame-stability** remains untouched. The new private pair is
**2.4.6-recovery-records**; public 2.2.0 is unchanged. No battery-sleep fix or
whole-head-unit reboot fix is claimed.

## What the retained logs establish

The December 16 pre-install collection contains 16 retained resident generations
(26–41), spanning multiple builds and the failed dual trial. All 346 original
HUD stdout/stderr hashes verify. The 114 regular restart/persistence files have
714 corresponding command-output hashes. Detail/critical duplicate events were
merged by generation, resident PID and worker-start sequence using the existing
`analyze_dual_car_stability.py` from the separate crash-analysis worktree; its
source identity is recorded privately. That worktree was not modified.

Across these **mixed historical builds**, 15 distinct `RPM stale` exits, two
diagnostic-reply-stuck exits and two recovered display-read exits are retained.
The 120 `factory_navigation_request` exits are handoff classifications, not 120
crashes and not proof of 120 navigation sessions. Rotation, reported drops and
missing pre-reboot endings prevent complete-drive claims.

The latest pre-update session (generation 41) has a normal factory handoff at
07:34:26 Chicago and a stale-frame withdrawal at **07:37:07**. At the latter,
the frame was 479 ms old at `selection_ack`, while the latest RPM cache was only
8 ms old and no RPM send was in flight. The cache was fresh; the frame was old.
The already installed pre-send fresh-cache correction does not eliminate an
after-selection timeout. This event is not proof that the RPM producer died,
that optional sending caused this particular delay, or that 300 ms stale-shift
protection should be relaxed. Worker 3 subsequently started in that session.

## New native crash finding

The saved `supra-resident-qnx.core` reports PID 237623, thread 1, SIGABRT (6).
Its retained archive timestamp is December 14 16:04:19 UTC, consistent with the
second failed dual trial (generation 39), whose worker recorded clean teardown
but whose parent never recorded a normal worker exit/terminal event.

The core's first 4096 executable bytes match the retained dual supervisor, and
its first libc/libstdc++ pages match the retained target libraries. This is
**first-page corroboration**, not a recovered hash of the entire live image.
The stack contains `Resident::reap()+0x6c`, immediately after the original ARM
call to `std::ios_base` construction, together with locale construction and the
verbose terminate handler. The fault location resolves to `SignalKill`.
`tools/audit_resident_abort_core.py` pins and verifies these observations.

GDB could not unwind a complete backtrace. The stack candidates and native call
corroborate an abort in the stream-construction/reaping path; the underlying
locale-runtime failure, allocation state and causality of the entire iDrive
restart remain unresolved. The dual trial stays suspended. The installed
supervisor has the same general stream-reading pattern, but this is not proof
that every production dropout had the dual-trial cause.

The two retained `NavNBTEvoController` watchdog reports are dated **November 16**;
the old RPM-candidate core is dated **November 17**. They are not new December
16 incidents. Duplicate `/var/dump` and `/fs/sda1/dump` copies were deduplicated
while retaining their provenance.

## Implemented changes

1. `readRecord` reads bounded regular files using POSIX I/O. Whole worker results
   over 16 KiB, missing/truncated/unreadable results, directories, FIFOs and
   symlinks cannot authorize restart. Partial reads work; repeated EINTR is
   bounded. Evidence tails are separate from complete-result admission.
2. Supervisor fault JSON, boost trace fields, pressure-cycle summaries and boost
   journal records use direct string construction. Numeric formatting and fields
   remain unchanged. This removes stream/locale construction at these recovery
   and repeated diagnostic points. It does not remove every C++ runtime use or
   prove the underlying library fault has been repaired.
3. The existing feed accepts current HP/TQ demand derived from the actual
   acquisition profile. Shift cue, Ramp and speed-only views do not poll hidden
   HP/TQ fields; returning to a dashboard needing them resumes acquisition.
   Saved field selections are preserved. This is a narrow reuse of the separate
   factory-pattern work, not a merge of its unqualified notification/client code.

The fast 10 ms RPM request policy, callback wakeups, original receipt timestamps,
300 ms stale-shift protection, single diagnostic owner, gear demand in Ramp,
factory priority, explicit STOP and clean/uncertain teardown rules remain.
Demand gating cannot preempt an already blocked optional send; it is **not full
send-path isolation**. No guessed power state or zero-RPM shutdown rule was added.

## Offline validation

Tests execute the real host worker/supervisor with disclosed DSI and loopback
display fixtures. They are not a full HU boot, native MOST acceptance, electrical
sleep measurement, ECU acquisition-time measurement or physical HUD scanout.

| Check | Final result |
|---|---|
| RPM/recovery | Seven cases passed: lost reply, blocked send, factory and STOP during retry, uncertain cleanup, recovered header and body timeouts |
| Diagnostic recovery | Five cases passed: lost reply, late reply, hidden demand, STOP during retry and uncertain cleanup |
| Real reaping/evidence | Normal factory-race controls plus missing, oversized, malformed and incomplete result rejection; first evidence retained; failed storage blocks resume |
| Bounded file reads | Partial read, EINTR limit, I/O failure, truncation, oversized result, FIFO/directory/symlink refusal passed |
| Boost retention | Coalescing, rotation, restart, partial-write/storage failure and nonregular-file refusal passed |
| Layout demand | All eight layout scopes and HP-only/TQ-only profiles; five live view changes preserved saved fields and continued RPM |
| Three-second zero-RPM fixture | Dashboard: 38 sport Gets; Shift cue: 0; Shift cue + Ramp: 0. Ramp retained 30 diagnostic requests for gear; Shift cue used none |
| Explicit SIGTERM | All three views released resources and exited in 3.5–5.6 ms in the healthy fixture; not a blocked-send or factory-shutdown timing claim |
| Final steady shift cue | Five complete crossings, none missed; worst source-threshold-to-selection 16.230 ms |
| Final flashing cue | Five complete crossings, none missed or initially dark; worst threshold-to-selection 16.583 ms |
| Pixel/source correspondence | 281 steady and 290 flashing selected frames matched the source RPM/shift reference |
| Upgrade/rollback | 54 before/after interruption cases, all eight settings including later choices, permanent enable, menu and handoff preservation; unknown binaries/fault refused |
| Existing controller checks | 29 upgrade tests and eight permanent-startup tests passed |

Failed/limited attempts remain private: the first dynamic-demand test used the
wrong host clock epoch and an unused preference environment name; the corrected
run uses production CLOCK_MONOTONIC and the real preference variable. Two early
RPM runs used unrecognized case names and duplicated the lost-reply control;
they are not counted. The runner now rejects unknown case names. Native trace
attempts stopped at an undisclosed memcpy boundary until it was modeled. Core
symbol accounting was corrected to recognize nonzero QNX PLT imports marked
SHN_UNDEF. None of those attempts are presented as successful independent tests.

## Target artifacts and readiness

Both affected applications compile with the retained QNX 6.5 SDK, GCC 4.4.2,
`gcc_ntoarmv7le_gpp`, GNU++98/O2 in an isolated network-disabled container.
ARM32 little-endian ELF/interpreter/dependency and strong-import checks pass
against the retained target runtime. No target binary was executed this turn.

| Artifact | SHA-256 |
|---|---|
| Supervisor | `45e938cf5627737920c42dd7fd0d0b78bc8a7c1e330caeacc00decc3d03ec4b9` |
| Worker | `b0bc71bb756fae467c128fb233f42ffef6ab800756a34a12d40ff2d3d5cbca1f` |
| Upgrade ZIP | `ac7102dc3851cee646cdedc7aa7b905dbc5221d57764e46afc110a8782776155` |

The package includes the exact December 16 installed rollback pair. A separately
built QNX recovery-record self-check runs the same reaping/retention cases in a
new private temporary directory, without capture or service connections. It is
statically audited, not target-executed. Its test uses child processes and file
writes/synchronization; it is not a read-only vehicle check. Future execution
requires authorization and exact-owned cleanup. See the
[next-session handoff](NEXT-RECOVERY-RECORDS-2026-12-16.md).

## Battery warning: actual result and remaining boundary

The warning appeared on entry and disappeared after engine start. Exact wording,
Check Control identifier, energy-management history, sleep transition and current
draw are absent. The retained `system.log` covers roughly 20 seconds of multimedia
activity, not the required shutdown interval. A saved clean STOP result does not
prove factory ignition-off stops our detached resident. This lifecycle gap
predates 2.2; repeated recovery activity is a plausible contributor, not a
diagnosed cause of the warning.

Original `OnOffHuOmapApp` initialization was executed offline up to its application
startup boundary. It constructs 25 import entries, including
`PowerStateControllerJacinto.DSYSNBTLifecycleInfo` at index 17, and an exported
`PowerStateController.DSYSNBTLifecycleInfo`. The information interface is distinct
from lifecycle control. Native entry/constructor logic executed; string storage,
component-address storage, memcpy and application-manager initialization were
explicit inert fixtures. No service, subscription, power command or OS boot ran.

The concrete remaining boundary is the information-event contract, state meanings
and delivery to our actual client. Registration alone is insufficient to decide
when to stop and resume the HUD. The generated response deserializer is retained
for further bounded qualification; its existence is not a validated sleep signal.
**Battery sleep is not fixed by this candidate.** Unnecessary optional traffic is
reduced, but RPM and selected gear requests deliberately continue at valid zero
RPM until a real lifecycle stop is established.

The physical evidence still needed is an exact warning/energy fault and qualified
shutdown history. Normal service/connection use can change wake conditions, so
an open ENET/maintenance session cannot itself certify natural vehicle sleep.
No connection, service restart, startup edit, firmware/coding change, fault clear
or vehicle RAM operation occurred. Original inputs and other worktrees remain.

[Sanitized evidence](evidence/stability-power-20261216.json) ·
[Original battery review](BATTERY-SHUTDOWN-REVIEW-2026-12-15.md)
