**21 December update:** [Both complete fresh-boot qualifications passed](DUAL-QUALIFICATION-2026-12-21.md). The new receipt enables the bounded stationary-trial package only. The failures and disabled packages described below remain historical evidence. Installed HUD unchanged.

# Dual-display recovery integration — 16 December 2026

**19 December update:** [Startup correction and qualification status](DUAL-STARTUP-2026-12-19.md). Native request-pin routing is corrected experimentally; full repeated runs remain incomplete after host sleep/source interruptions. This review kit remains disabled and cannot activate a car trial.

This is a new, isolated combination of the dual-display application and the
recovery-record correction. Installed 2.4.6-frame-stability, its settings,
permanent enable, menus and the vehicle remain unchanged. Old upgrade-kit-09 is
suspended; its previous receiver receipt does not qualify these new binaries.

**Completion decision: implemented and built, but the next car trial remains
blocked on repeated receiver-emulator startup.** One complete boot passed all
three application sequences; the next two fresh boots failed the factory
baseline before the application launched. The review package contains exact
current-baseline rollback and explicitly sets `stationary_trial_ready=false`.
It has no qualifying receipt, so trial activation is refused. Do not take the
owner back to the car to resolve this offline prerequisite.

## Reference comparison

The retained reference is `ryseek/Supra-iDrive6-Android-Auto` at
`a0242e1c30d17b138845c18d6bf86ae0cd99ead6`, specifically milestone-7 cluster/video
README, supervisor, service_spawn, native/control and native/native_screen.
Its precursor reports two owner-observed G30 map sessions and restored factory
dials. That is evidence for its cluster route, not our simultaneous HUD/cluster
application, our Supra firmware profile or its current uninstalled source tree.

| Concern | Reference | Integrated application |
|---|---|---|
| Producer | Dedicated Android Auto video helper and factory mm-renderer | Dedicated dashboard helper with native Screen; no Android Auto |
| Surface | Secondary 800×480 QNX surface into factory PiP/Guidance | Same class of path; native Supra receiver consumer measured 460×237 |
| Factory ownership | Preserve original window1056; own window268444456 | Preserve original windows; own window268444457 and resource0x02000004 |
| Shutdown | Reap helper before releasing address/lease; retain ownership on uncertain cleanup | Require helper exit and clean terminal reply before deleting its cluster resource; uncertain cleanup cannot emit CLEAN |
| Diagnostics | Separate child output and terminal/control channel | Child stdout goes to stderr; bounded strict terminal record stays separate |
| Display independence | Cluster route proven in precursor; HUD selection withdraws cluster | One combined receiver run demonstrates simultaneous output; HUD compact strip remains mirrored. HUD On + cluster Factory Only is unavailable, not a supported mode |

## Corrections

The fresh core's SIGABRT and partial stack corroborate an abort around
`Resident::reap()` / stream initialization. They do not establish the cause of
the whole head-unit reboot. Integrate the already prepared bounded POSIX record
reader and direct evidence formatting instead of constructing C++ streams in
that completion path. Keep malformed/absent/oversized results rejected.

Two integration defects were also corrected: removing the cluster resource now
requires a confirmed stopped/reaped producer; optional factory HP/TQ demand is
the union of the selected HUD fields and independent cluster fields. Hidden HUD
fields do not drive polling. The fast RPM cadence, fresh-cache and late-removal
recovery, first-on shift behavior and single diagnostic owner remain intact.
No lifecycle sleep gate or unqualified split sender was introduced.

## Trial evidence and containment

The existing normal-boot one-shot remains 120 seconds with an eight-second exit
grace. It does not modify factory startup files or permanent `enabled`.
The exact marker must be present, stale evidence is refused before consuming a
new request, and at least2MiB available space is required before launch.

Guard/result records now live in
`/var/opt/supra-hud/v1/dual-trial-evidence`, alongside three independently bounded
64KiB role logs. Readiness, child/session ownership, reaping and cleanup
transitions are flushed; no per-frame persistent write is added. An abrupt exit
can leave a durable prefix and an empty completion file; this is **unknown
cleanup**, not success. Filesystem survival across physical power loss remains a
target check. Collection includes these exact files and all retained trip slots.

A consumed token prevents a second unreviewed trial. A reboot does not make an
old STOPPED record evidence that the new trial stopped cleanly. Missing or
unclean completion still refuses automatic rollback; first preserve evidence,
then establish current owned-process state through the existing recovery review.

## Executed qualification

Runtime implementation is commit `4110ebf4020ec4d208b50e08bbf6bf33daf7fb49`.
The isolated QNX 6.5 / GCC 4.4.2 ARMv7 build was repeated from that commit and
reproduced all seven recorded outputs byte-for-byte. The supervisor, worker,
helper and unchanged dual menu pass the retained library/import-name audit
(32-bit ARM, EABI5, `/usr/lib/ldqnx.so.2`). This does not qualify every symbol
version or prove execution on the physical head unit.

| Check | Result and boundary |
|---|---|
| Actual combined supervisor reaping under QNX | Passed real process/file execution with inert children: fault retention, repeat throttling, RAM-log deletion/restart, failed storage refusal. No native MOST/graphics service was involved |
| Actual normal-boot guard under QNX | Clean stop at 120.237 s; early child exit at 0.146 s reported unknown cleanup; hung child ended at 128.129 s and reported unknown cleanup. Token replay refused, permanent enable unchanged |
| Worker resource ownership | Normal producer exit released the cluster resource. A hung producer retained its resource, emitted no removal request and reported `cleanup_verified=false` |
| Focused host failure controls | Bounded/malformed reads; private evidence ownership, lock and size limits; nonblocking producer queue; slow, missing, unclean and hung helpers; descriptor isolation; 15 real-process guard cases passed |
| Existing worker recovery | Eight frame interleavings, Mirror exit, lost diagnostic reply, display removal, factory activity during retry and STOP during retry passed at disclosed service fixtures |
| Fast RPM / shift cue | Actual feed/worker with modeled 3 ms DSI replies: seven threshold crossings each in steady and flashing runs; maximum threshold-to-selected-frame 19.338 / 17.981 ms, no missed/initially-dark cues. This was the Mirror fast-path test, not physical optical latency or simultaneous independent-display timing |
| Menus and field demand | Native menu handlers with host framework passed all cluster modes/layouts, 40 metric choices, focus/persistence/save-failure controls and preservation of eight HUD settings; seven actual worker demand cases passed |
| Exact transaction / rollback | 110 interrupted upgrade/rollback cases and 15 refusals passed, including stale trial evidence. Stop/health/mount boundaries modeled; no target transaction occurred |
| Paired receiver run 01 | Passed 55 states and 3,143 posts across sustained, actual two-minute guard and restarted phases; both 90-second holds passed. Complete HUD and cluster pixels restored exactly after each phase. No native reset or capture-start error |
| Fresh boots 02 / 03 | Failed factory-baseline initialization within the 120-second allowance, before custom drawing. These are retained failures, not app passes |

The paired run executes original receiver graphics with real host-built resident,
worker and producer. QNX Screen forwarding, telemetry and factory arbitration
events are disclosed host fixtures. Existing prepared kernel/peripheral
accommodations and a shared virtual clock remain part of the emulator. There is
no receiver application patch, debugger or forced callback in these runs.

### Exact remaining startup boundary

All three runs used the same QEMU executable, receiver-input hashes and unchanged
hmiemu working-tree diff. Run 03 was serial, after the separate QNX tests ended,
so concurrent QNX execution alone does not explain the failure. The two failed
boots logged 175 / 182 `KSS status not received` retries. Their paired SPI
record counts match in each direction (4,595 / 4,761 transfers), but only the
initial one-byte `00/00` exchange appears: no later acknowledgment exchange is
recorded through 136.276 / 141.795 seconds of graphics virtual time. This
establishes loss of initialization acknowledgment progress, not its root cause.
No missing acknowledgment was fabricated and no native check was bypassed.

Run 01 has one unmatched final transfer at shutdown; the strict cross-direction
audit refuses further correlation for that recording. Its separate image,
application-lifecycle and exact-restoration evidence remains valid.

The required next offline experiment is to account for the initial ready/transfer/
acknowledgment sequence in the retained FP/GP peripheral model, reproduce the
first divergence in an isolated model test, then repeat both full boots with
unchanged receiver inputs. Another blind retry, synthetic ACK or reused old
receipt is not qualification. The current evidence does not connect this
emulator startup failure to the earlier physical head-unit reboot.

[Machine-readable completion evidence](evidence/dual-recovery-20261216.json).

## Conditional next-connection handoff

This engineering checkpoint is not permission to connect. The only unmet
offline gate above is repeated paired-receiver startup/application qualification;
the package remains disabled until that passes. The steps below are an unapplied
handoff for a separately authorized session after the gate is closed.

For the next separately authorized parked session:

1. Pull all surviving installed-HUD and system crash evidence first. Record
   free space and exact installed supervisor, worker, menu, hook, eight settings
   and permanent-enable identities. Refuse a different baseline.
2. Run the packaged read-only loader/Screen prerequisite checks. Save originals
   and exact installed rollback before quiescing through the owned handoff.
3. Stage and verify the new pair, helper and exact dual menu; preserve all
   existing settings and enable bytes. Use `activate-trial` only. Permanent
   activation remains unavailable.
4. Read the actual saved cluster mode; a previous trial may have left Independent
   selected. Establish the owner-approved initial mode explicitly, preserving
   its original bytes for restoration. One owner-controlled normal restart.
   Keep Mirror initially while monitoring
   is ready, then select Independent. Verify factory instruments remain normal,
   the separate dashboard appears, and only owned graphics withdraw at expiry.
5. Run `collect-trial` before another restart: retain persistent guard/role logs,
   current RAM journal, trip records and fresh system restart evidence. Missing
   data is an observation gap. Do not repeat a consumed trial automatically.
6. Restore exact installed menu before exact installed pair using the packaged
   rollback after verified cleanup. Verify saved settings and enabled bytes.
   Do not leave this bounded experiment installed as a permanent release.

The physical Screen-to-receiver route, absence of another whole-HU reboot,
all-warning coexistence, optical latency and road endurance are not established
by host or receiver-emulator results. The battery observer remains a separate
prepared task; this integration does not claim to repair vehicle sleep.

[Verified GitHub/Drive recovery](DUAL-RECOVERY-BACKUP-2026-12-16.md) retains both successful and failed evidence plus the disabled review package.
