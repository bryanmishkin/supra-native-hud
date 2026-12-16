# Next car session: logs first, then the 2.2 stabilization worker

**Completed 16 December:** this is now the exact transaction/rollback handoff.
Do not repeat its baseline upgrade against the installed correction. Native
checks, permanent startup, eight settings and one normal restart passed.
[Current installation record](FRAME-STABILITY-INSTALLED-2026-12-16.md).
The instructions below preserve the reviewed original procedure.

Prepared offline on `fix/22-frame-stability-20261214`. Installed public 2.2.0 /
internal 2.4.6-rpm-display remains unchanged. The candidate is public
2.2.1-candidate / internal 2.4.6-frame-stability. This is the narrow preupload
frame-age correction on the released 2.2 source, with improved slow-call logging and exact late-removal confirmation handling.
It does not include dual-display, the trial guard, Horizontal, new menus or the
experimental telemetry/send-isolation branches. It is not a fix for the unexplained
iDrive reboot.

The package is `outputs/22-stability-upgrade-20261214/upgrade-kit-final` in the
16 November workspace, with `upgrade-kit-final.zip` alongside it. Read the selected
hashes in `docs/NEXT-DEPLOYMENT.json` and verify the package's SHA256SUMS before use.
The supervisor, handoff hook, My Vehicle menu, eight preferences/absences,
permanent enable and startup configuration must remain exact. The package includes
byte-exact 2.2 rollback. This is a worker correction, not a full reinstall.

## First: preserve logs before any change or restart

**15 December addition:** include the newly reported battery/electronics-shutdown
warning in the evidence review. Preserve its exact text/details and displayed
identifier, warning/parking/start times and parked ENET/OBD accessory state before
any restart. Do not clear warnings or fault history. The existing collector saves
HUD/system context; it does not qualify a vehicle energy-management diagnostic
read or an undisturbed electrical-sleep test. Read the
[battery power-lifecycle review](BATTERY-SHUTDOWN-REVIEW-2026-12-15.md).
The selected package remains byte-identical and is not a battery-warning fix.

Only on a separately authorized, parked-car session with the existing verified
connection, run the packaged collector. It defaults to an offline plan. The
actual command requires the current verified SSH socket and address, not guessed
addresses or a new service. Do not start diagnostics or a display experiment.

```text
python3 KIT/tools/collect_restart_evidence.py --execute --ssh-socket VERIFIED_SOCKET --head VERIFIED_HEAD --output NEW_SESSION/logs-first
```

The collector first saves all surviving HUD fault/worker/pressure records and all
16 persistent trip slots with both rotated segments, then reads the exact 2.2
component/menu identities and all eight preferences. A disabled or missing HUD
does not prevent the log pull. It then records time/uptime, process arguments,
free space and the existing system log, reads the core counter and inventories
`/fs/sda1/dump`, `/var/dump`, `/var/opt/sys/persistence/early` and `normal`. Regular files only
are copied; symlinks and device nodes are refused. `/dev/starter/watchdog` and
`/dev/starter/processproblems` are never opened. No target file is changed,
cleared or consumed. No new recorder is installed.

Crash copies default to 32 MiB/file, 128 MiB total and a 120-second phase deadline,
with 512 MiB local free-space reserve. Small restart records precede large cores.
The HUD phase has its own 120-second deadline. Limits are ceilings, not a required
waiting period. The collector uses already-used target `ls`, `cat`, `dd`, shell
file tests and read-only context commands. It does not require target `printf`,
`rmdir`, Python or a new binary. Partial/time-limited copies and unavailable files
remain explicit. Review incomplete evidence before a restart; do not label a
bounded prefix a complete core or missing logs proof that no crash occurred.

Read back and hash-check the local raw files against the manifests. Inspect
`session.json` and both manifests before staging. Preserve original bytes privately;
these are live-file copies, not an atomic snapshot. If access fails, follow the
existing documented connection workflow, preserving the running head unit and its
logs. Navigation guidance is not SSH enablement. Do not restart merely for access.

## Install only after the logs are secured

Use the packaged `tools/v2_upgrade.py`. Every phase defaults to a printed offline
plan unless `--execute` is supplied. `--kit KIT`, `--ssh-socket VERIFIED_SOCKET`,
`--head VERIFIED_HEAD`, and a **new** `--output` evidence directory are required for
each live phase. Use `--menu-package KIT/unchanged-menu` for activation/rollback.

1. Confirm exact current 2.2 hashes, unchanged menu and read-only menu filesystem,
   fresh settings/absence snapshot, permanent enable, storage and advancing
   RPM/heartbeat with `preflight`. Unknown files, faults or ownership stop the
   transaction; do not delete markers to pass it.
2. `stage` the exact candidate and rollback. Run only the existing no-vehicle-I/O
   `--self-check` and `--self-check-boost-diagnostics` on the staged worker using
   the retained loader environment. Preserve their output and exact hashes.
3. `freeze` through the existing clean-stop path, then confirm the custom row is
   gone and both factory displays are normal. `switch`, `verify-settings`, then
   **activate** with the unchanged-menu companion. Do not use `arm` or a timed
   trial. The exact existing supervisor is skipped during replacement.
4. Verify new worker identity, unchanged supervisor/menu/handoff/configuration,
   all eight settings and permanent enable before the owner's **one normal iDrive
   restart**. Verify `verify-candidate` and `verify-settings` afterward: progressing
   RPM/heartbeat, same healthy worker during the short check, correct hashes and
   no quarantine. Confirm the owner's selected view is updating and both factory
   displays are normal. Shift cue only can be intentionally dark below threshold.
5. Save the final evidence, close the owned maintenance connection and release the
   owner. No five-minute stability test or dual-display trial is part of this session.

Exact staged path is derived by the controller from the manifest hash. Use that
path from the phase evidence; do not reuse a previous transaction's stage.
The existing package is self-contained and does not depend on the active checkout.
No firmware, coding, service restart or startup-file edit is involved.

## Rollback

Use this same kit and its original 2.2 worker. After preserving any failure logs,
freeze only through proven cleanup, then run `rollback` with `unchanged-menu`.
The controller verifies the exact original menu and restores the original worker,
retaining permanent enable and every supported current preference. It does not
restore old defaults or overwrite settings changed by the owner after installation.
Verify original hashes and normal operation. If cleanup is unknown or the head
unit unexpectedly reboots, stop and preserve the evidence; do not use an old
STOPPED file as proof or rearm the dual trial. Recovery then requires review of
the actual post-reboot state, as in the previous exact restoration.

## Evidence limits

Offline transaction interruption tests, original receiver rendering and static
QNX compatibility checks are qualification evidence. The new target binary still
needs its staged native checks and one restart. Road endurance is unproven.
The correction refreshes an unsent frame after a validated delayed presence query;
source loss and post-upload/selection staleness still withdraw safely. Recovered
crash records may explain the failed dual trial; installing this correction does
not establish that explanation.
