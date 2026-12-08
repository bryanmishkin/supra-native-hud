# V2.2.1 stabilization candidate — offline preparation

Installed V2.2 and its menus are unchanged. This kit replaces only the supervisor and worker during a future authorized session. It has **not executed on the head unit**. The historical `v1/` slot is exact installed V2.2 rollback; `v2/` is candidate V2.2.1. All15 original identities are pinned in the controller, not trusted from an arbitrary package manifest.

The candidate uses one sequential diagnostic connection for pressure4205/4201 and verified manual gear5940. Errors discard that connection; the next attempt opens a new one. Late or unsolicited pending bytes are never reused as another request's response. Short failures use bounded progressive retry delays; sustained failures retain a one-second retry ceiling. The100ms pressure-pair deadline,300ms display expiry and validated gear mapping remain unchanged. A complete pressure pair is published before the separate gear read finishes. RPM, factory handoff and cleanup remain independent.

Gateway error headers, connection generations and reuse are now recorded explicitly. Worker exits retain parsed reasons and bounded result/stderr tails instead of a startup-only prefix. Duplicate trip timestamps are removed. A failed RAM-log write or rotation disables that journal while acquisition continues; persistent logging has its own existing failure controls. Neither missing logs nor unavailable readings are converted to success.

## Next authorized session

1. Pull surviving logs first. Use the existing verified connection and read-only preflight to compare all15 installed identities against this kit's exact V2.2 baseline. Verify the already installed menu separately; this package does not install, remove or rewrite menus or preferences.
2. Stage the two candidate files and exact V2.2 rollback. Use the existing cooperative freeze, verified cleanup, switch and one-boot arm workflow. The owner performs the normal iDrive restart. Startup files, firmware, profiles and hooks remain untouched.
3. Verify the actual QNX diagnostic JSON self-check, advancing RPM/heartbeat, valid pressure/gear records, `connection_generation`/`connection_reused`, absence of logging errors, and parsed worker-exit records after a factory handoff. Confirm radio/navigation yield and automatic return, menus/settings and normal displays. Static audit and host tests are not these target checks.
4. Collect evidence before committing the accepted candidate. Preserve existing fault gates and rollback on an unsuccessful trial using proven cleanup. No new five-minute parked endurance wait is required by this kit. A later normal drive is still needed to assess intermittent real-car boost loss.

`python3 tools/v2_upgrade.py preflight --kit .` is an offline plan by default. Vehicle operations require separate authorization, `--execute`, the existing SSH master and a fresh local evidence directory. The controller never reboots. Its existing phases are `preflight`, `stage`, `freeze`, `switch`, `arm`, `observe`, `collect`, `commit --visual-acceptance-complete`, and `verify-candidate` after an owner restart.

Rollback restores only the exact V2.2 binary pair; the existing V2.2 menu remains compatible and stays installed. It preserves preferences, trip logs and the separately retained repaired-V2.1 recovery. Unknown files, fault markers or uncertain cleanup must not be cleared or overwritten. Do not use this kit's `v1/` label as a claim that it contains historical V1.

## Evidence and limits

See `V2-2-1-STABILIZATION-2026-12-07.md` for measured fault tests and static target audit. Simulated faults model the saved error sequence; they are not an original vehicle packet replay. Connection reuse reduces socket churn, but has not established the cause or elimination of the car's intermittent outage. The installed300ms stale limit still produces dashes during missing data.

The existing16-resident-session, two256KiB segments/session,8MiB free-reserve retention remains. These are sessions, not a guarantee of16 drives. Rotation and sudden power loss can discard history. The controller collects known trip records and original RAM/error journals; preserve raw copies privately before a restart. No additional packet recorder or startup change is included.
