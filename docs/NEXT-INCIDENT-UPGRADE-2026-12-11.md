# Next car visit: pickup incident logs first, then the prepared correction

Prepared offline. The installed build stays unchanged until the next owner-authorized connection. No MOST capture, gear diagnostic, speed/shift experiment, full reinstall or extended stability run is included.

## Incident to preserve

Owner report: on **10 December 2026, between 5:05 and 5:25 p.m. America/Chicago** (23:05–23:25 UTC), during a pickup, the entire performance display froze, disappeared and did not return. Factory speed continued normally. This is an observation, not a confirmed process crash or diagnosed missing reply. Preserve all surviving records before narrowing analysis to this window, including the preceding boot and subsequent terminal/recovery events. Do not substitute the earlier optional-metric timeout for this new failure.

## First action: original logs, including a stopped or faulted HUD

At the car, park, connect the Mac and leave iDrive running. Do not restart iDrive, stop the HUD, change settings, clear fault/disable markers or begin installation before copying the logs. Engine start, revving and a gear exercise are not required to retrieve files.

Use the established authenticated connection with the current Ethernet address/routes verified. The collector requires that existing connection and performs no access enablement. It does not require a healthy worker. Navigation guidance changes HUD ownership and is not SSH enablement; preserve evidence before using a handoff as a recovery action.

From the current checkout, the default command prints the exact read-only inventory without connecting:

```sh
python3 tools/collect_hud_stability_logs.py --baseline my-vehicle-20261210
```

The collection command for the next authorized visit uses values from that session and a new private directory:

```sh
python3 tools/collect_hud_stability_logs.py --baseline my-vehicle-20261210 \
  --execute --ssh-socket "$VERIFIED_SSH_SOCKET" --head "$VERIFIED_HU_ADDRESS" \
  --output "$NEW_PRIVATE_LOG_DIRECTORY"
```

Copy fault-first/recent records, activation and terminal state, supervisor/worker identity, admission/heartbeat, current and previous worker/pressure journals, both boost-error rotations, all16 trip slots with both detail and critical-event segments, startup/coverage/handoff evidence, all eight settings/absences, and exact installed binaries/menu. Preserve original stdout/stderr and hashes, unavailable files, clock brackets and process/network/storage context. The bounded collector cuts off at120 seconds with at most20 seconds per read. It refuses existing evidence directories and symlinks/special files. It makes no target writes or diagnostic requests.

Verify every retrieved file hash and complete/unattempted inventory before any restart. Logs can rotate or lose buffered tails; all surviving files do not imply a complete drive. Correlate worker generation and wall-clock anchors, rather than combining unrelated monotonic timestamps. Inspect last fresh RPM/frame, last sent request/reply, heartbeat progression, worker result/exit, clean withdrawal, factory ownership, fault/quarantine and any restart decisions. Distinguish freeze, clean withdrawal, process failure and supervisor quarantine. No specific cause for this incident is established offline.

## Matched upgrade

The prepared private kit targets the exact installed **2.4.4-minimal / My Vehicle** pair and five-file menu. Candidate **2.4.5-recovery-menu / public2.2.0-candidate** combines the already-tested diagnostic-recovery pair, organized view-specific menus and gear in Shift cue + Ramp. This is not a public release and does not establish that the pickup incident is fixed.

Both old and new versions support all eight view numbers and the same preference formats. Preserve all eight preferences/absences, permanent `enabled`, repaired handoff library, original startup files and unrelated plugins. Do not select a new mode or alter speed/shift thresholds. Rollback is the exact installed2.4.4 pair/menu; the older public2.1.1 recovery remains separately retained.

The private kit is `outputs/incident-upgrade-20261211/upgrade-kit` relative to the workspace root. From that directory these commands only print plans:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/organized_menu_upgrade.py preflight --hud-kit hud-upgrade --package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py rollback --kit hud-upgrade --menu-package menu-upgrade
```

After logs are verified, inspect the actual failure and current identities. A faulted, frozen or unknown state is not a healthy upgrade baseline: preserve it and resolve the recorded condition through the existing reviewed recovery process before proceeding. Do not clear an unknown fault or bypass cleanup to make installation pass. The new kit intentionally retains these checks.

With exact baseline, runtime/menu, permanent enable, settings and health verified: stage the matched worker/supervisor and menu; perform existing staged loader/encoder and diagnostic-log self-checks; cooperatively stop and prove cleanup; switch under the owned inhibition; activate the menu through the established storage-permission procedure; restore read-only protection; then use normal HUD `activate`, preserving permanent enable. Never use one-boot `arm` for this upgrade.

Perform **one ordinary owner-operated iDrive restart**, followed by short exact candidate/settings verification and advancing RPM/heartbeat. Confirm the HUD returns normally. Save results, close the owned access session and disconnect. No five-minute test. Road endurance remains a later observation.

## Recovery and remaining boundary

Rollback restores the exact old menu first, then the matched old HUD executables after read-only protection is restored. All eight current settings and permanent startup remain; no layout translation is needed. Unknown files, changed settings during the initial switch, partial/foreign snapshots and unproven cleanup stop the transaction for review.

The native menu/renderer/recovery evidence is reused; packaging and host filesystem interruption tests are separate from QNX execution. Target loader checks, actual incident evidence, physical restart and road reliability remain unperformed. Logs are the first action even if the HUD is still dead. The installation proceeds only after its existing identity/health/cleanup requirements are met.
