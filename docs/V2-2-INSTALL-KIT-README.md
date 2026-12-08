# V2.2 reference-car upgrade — prepared offline

Current reference-car state: [V2.2 installed with native menus](V2-2-INSTALLED-2026-12-07.md). Preparation-only statements below describe the pre-install evidence, not the current installation.

This kit replaces only the supervisor and worker. Its `v1/` rollback slot contains the **exact repaired V2.1** verified on7December; `v2/` contains V2.2. All15 baseline identities remain pinned. No startup configuration, factory firmware, hooks or V4 files change. The kit has not been deployed.

V2.2 adds DME12 read225940 to the existing pressure thread. Only owner-verified raw0C/C0/81/82/84/88/90/A0 displays N/R/1–6. Other states, failed replies and samples older than300ms display unavailable. Pressure and gear requests are serial; RPM and shift drawing remain independent.

A transient missed pressure read retains only the last complete accepted pair with its original timestamps. The unchanged300ms freshness and100ms pair-skew limits still expire stale pressure. Malformed/negative/sentinel replies clear the value. This addresses the observed brief timing blanks, not an established explanation of Saturday's ride-long dashes or every row disappearance.

## Readiness and next authorized parked session

1. Preserve surviving V2.1 logs first. Run the existing read-only preflight against the exact repaired installation and verify normal displays. No automatic reconnection/restart is performed.
2. Stage the exact two-binary upgrade and rollback. Cooperatively freeze, verify cleanup, switch, and arm one boot. The owner performs the usual normal iDrive restart.
3. Check target log formatting using the existing no-network `--self-check-boost-diagnostics`. Verify the new `trips-v22/index`, matching start record and progressing pressure/gear events are present and valid JSON. Static ABI success is not target execution proof.
4. Verify N/R/1–6 while parked, then normal radio/navigation yield and automatic return. Check advancing RPM/heartbeat, numeric boost when fresh, gear expiry/recovery and absence of logging failures. Do not demand loaded boost or high RPM while parked.
5. Use the existing uninterrupted acceptance/commit policy. Preserve logs before any correction or restart. A later ordinary drive remains necessary to assess sustained disconnected operation and the unreproduced Saturday failure.

From the kit, `python3 tools/v2_upgrade.py preflight --kit .` prints an offline plan. Vehicle operations require a separately authorized session, `--execute`, the existing SSH master and a new local evidence directory. The controller never reboots. Follow the existing staged phases: `preflight`, `stage`, `freeze`, `switch`, `arm`, `observe`, `collect`, `commit --visual-acceptance-complete`, then `verify-candidate` after an owner restart. Existing fault/identity/cleanup/acceptance gates remain intact. These instructions are preparation, not authorization to run them.

On a failed trial, collect first, obtain proven clean stop using the existing transaction, and `rollback` to the exact repaired V2.1 pair. Unknown binaries, fault markers or uncertain cleanup require review; do not clear them. Rollback preserves logs. It does not erase the new archive or change startup files.

## Settings and native menu package

The supervisor reads `dashboard-mode` (`on` / `off`) and cleanly withdraws its worker when Off. Turning On waits for acknowledged factory idle and does not clear a fault. A missing preference defaults On; invalid content suppresses drawing. The preference persists across a new supervisor session.

The worker reads `shift-light-enabled` (`on` / `off`, default On), `shift-mode` (`steady` / `flash`, default steady) and `shift-rpm` (1000–7000 in 100 RPM steps, default6500). Off removes the shift-light pixels entirely without stopping the dashboard or changing the stored threshold/mode. Re-enabling above the threshold starts the flashing light ON. Changes are read during the normal100ms frame loop. Invalid threshold changes retain the last accepted value; a fresh worker with no valid value defaults6500. The UI range is an input bound, not an engine calibration or limiter change.

The portable controller has separately invoked `dashboard --dashboard-mode on|off`, `shift-enabled --shift-enabled on|off`, `preference --shift-mode steady|flash`, and `threshold --shift-rpm 6500` phases. Each verifies the candidate identities and performs an atomic preference update without clearing faults. These phases are unapplied preparation and require the same explicit execution/session controls as other vehicle actions.

The separate native menu now uses the working **Media/Radio** entry and a rotary RPM slider: turn to save, press to finish, Back to return. Native actions, application persistence and combined HUD verification are documented in [the installation review](V2-2-INSTALL-REVIEW-2026-12-07.md). The combined bundle supplies an exact-owned five-file menu transaction alongside this unchanged two-binary HUD transaction. It never remounts storage or restarts the head unit. Fresh runtime, plugin-parent storage/permissions, physical controls and full head-unit reboot checks remain required. Menu rollback must remove its exact-owned discovery directory before restoring V2.1; the two-binary rollback alone does not uninstall the menu.

## Retention contract

`/var/opt/supra-hud/v1/trips-v22/` is on the existing persistent application filesystem, not RAM5. It retains16 **resident sessions**, not a guaranteed count of drives. Worker handoffs remain in the same session. Each has a start record and two256KiB segments; total data is8MiB plus under64KiB of small metadata. Writes require an8MiB free-space reserve plus32KiB margin. Reaching a segment/session limit discards oldest history with explicit markers. Frequent head-unit wakes may consume slots without a drive.

Events include first/periodic boost failure detail, recovery, ten-second healthy summaries, gear changes, worker exit reasons/stderr, terminal cleanup and loss/rotation counters. Repeated boost failures are coalesced rather than filling persistent storage every polling cycle. Original bounded RAM journals and V2.1 fault/error files remain available. This is selected diagnostic retention, not lossless raw capture of every frame.

A new resident session syncs its small allocation/start metadata. Per-event writes do not fsync on the HUD handoff path, so sudden power loss can lose recent events. Invalid allocation state, low space, partial writes or nonregular files disable affected logging and report the failure; they do not make a missing reading zero or stop factory operation. Filesystem stalls have no new hard real-time guarantee. Do not delete/reinitialize an ambiguous index without preserving the archive.

`collect` includes all49 known trip metadata/data paths, the dashboard/shift preferences and existing journals. Copy them before restarting. Analyze the directory offline with `python3 tools/summarize_trip_logs.py /copied/trips-v22 --output /new/summary.json`. It reports partial/bad records and never fills gaps or repairs originals. Copy outputs privately; factory profiles and target binaries do not belong in Git.
