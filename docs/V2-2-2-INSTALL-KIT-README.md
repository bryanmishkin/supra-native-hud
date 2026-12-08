# V2.2.2 quality candidate — offline preparation

Installed V2.2 and its menus are unchanged. This kit replaces only the supervisor and worker during a future authorized session. It has **not executed on the head unit**. The historical `v1/` slot is exact installed V2.2 rollback; `v2/` is candidate V2.2.2. All15 original identities are pinned in the controller. The previous V2.2.1 package remains preserved separately.

The verified DME5940 gear source replaces the obsolete automatic-gear poll. RPM/HP/TQ polling rates remain unchanged. Shift activation is immediate at the selected menu RPM; release occurs100 RPM below it to prevent chatter. Disabling the light, changing the threshold or losing fresh RPM resets the latch. Flash phase has its own125ms wake, using the original source timestamp. The300ms stale limit is unchanged.

The candidate includes V2.2.1's shared sequential diagnostic connection and fault isolation. This revision caps prolonged retry delay at500ms instead of1000ms. The tradeoff is up to two retries/second per reader during prolonged failure after the initial attempts. It never treats late, invalid or unavailable data as fresh. The100ms pressure-pair deadline is unchanged.

Static tach coverage tiles and identical-frame encoding are cached; preference bytes are reread at100ms intervals using the existing validation. RAM logs are buffered and serviced on100ms intervals, rather than flushed after every transport operation. Scheduling/I/O may extend that interval; this is not a crash-durability guarantee. Failure disables the affected RAM journal with an explicit warning while acquisition/display continue. Existing persistent-session journals, fault gates and cleanup requirements remain intact.

## Next authorized session

1. Pull surviving logs first. Compare all15 installed identities against the exact V2.2 baseline using the existing read-only preflight. Verify the installed menu separately; this package changes no menus or preferences.
2. Stage the two candidate files and exact V2.2 rollback. Use the existing cooperative freeze, verified cleanup, switch and one-boot arm workflow. The owner performs the normal iDrive restart. Startup files, firmware, profiles and hooks remain untouched.
3. Verify the QNX diagnostic JSON self-check, advancing RPM/heartbeat, valid pressure and gear records, connection generations/reuse, absence of journal warnings and retained exit reasons. Confirm radio/navigation return, menu control of dashboard/light/flash/RPM, and normal displays. Host timing and static import checks do not establish target timing or execution.
4. Collect evidence before committing acceptance. Preserve fault gates and rollback on an unsuccessful trial using verified cleanup. No additional five-minute parked wait is prescribed. A later ordinary drive remains necessary to assess the real intermittent boost loss; do not require the owner to induce high RPM while parked.

`python3 tools/v2_upgrade.py preflight --kit .` produces an offline plan by default. Vehicle operations require separate authorization, `--execute`, the existing SSH master and a fresh evidence directory. The controller never reboots. Existing phases remain `preflight`, `stage`, `freeze`, `switch`, `arm`, `observe`, `collect`, `commit --visual-acceptance-complete` and `verify-candidate` after the owner restart.

Rollback restores the exact installed V2.2 pair. It preserves menus, preferences, trip logs and separate repaired-V2.1 recovery. Do not clear unknown files, fault markers or uncertain cleanup. The `v1/` label does not mean historical V1 software.

## Evidence and limits

Read `V2-2-2-QUALITY-2026-12-07.md` for measured results and retained failed controls. Simulated faults are not original packet replay. RAM-log rotation/buffering and sudden power loss can lose recent diagnostic history. Persistent retention remains16 resident sessions with two256KiB segments each and an8MiB reserve; sessions do not guarantee an equal number of drives. No new recorder, startup change or V3 receiver modification is included.
