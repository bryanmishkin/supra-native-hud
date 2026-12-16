# Dual-display recovery integration — 16 December 2026

This is a new, isolated combination of the dual-display application and the
recovery-record correction. Installed 2.4.6-frame-stability, its settings,
permanent enable, menus and the vehicle remain unchanged. Old upgrade-kit-09 is
suspended; its previous receiver receipt does not qualify these new binaries.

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
| Display independence | Cluster route proven in precursor; HUD selection withdraws cluster | Simultaneous custom HUD+cluster and Factory Only remain our additional behavior to qualify |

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

## Qualification and next connection

This engineering checkpoint is not permission to connect. Completion requires
the new exact artifacts to pass repeated paired-receiver sequences, the actual
120-second guard, native QNX reaping, focused recovery/timing tests, target
import audit and the exact-baseline transaction rehearsal. Final measurements
and archive links are recorded in the task's completion evidence.

For the next separately authorized parked session:

1. Pull all surviving installed-HUD and system crash evidence first. Record
   free space and exact installed supervisor, worker, menu, hook, eight settings
   and permanent-enable identities. Refuse a different baseline.
2. Run the packaged read-only loader/Screen prerequisite checks. Save originals
   and exact installed rollback before quiescing through the owned handoff.
3. Stage and verify the new pair, helper and exact dual menu; preserve all
   existing settings and enable bytes. Use `activate-trial` only. Permanent
   activation remains unavailable.
4. One owner-controlled normal restart. Keep Mirror initially while monitoring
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
