# Next car session: stabilized minimal HUD modes

**Completed10December:** this exact candidate is now installed, with restart/settings/startup verified and My Vehicle entry confirmed. The owner retained it after a diagnostic stall recovered through factory handoff. Read [installation and remaining failure](MINIMAL-INSTALLED-2026-12-10.md). The instructions below are the historical transaction/rollback record, not an instruction to reinstall. A separate offline recovery pair requires a newly prepared current-baseline correction kit.

Prepared offline for the next separately authorized car session. This combined candidate is **internal 2.4.4-minimal / public 2.2.0-candidate**, from installed public **2.1.1 / internal 2.4.1 + handoff-20261209**. It is not installed or publicly released.

## Changes and preservation

The candidate combines the qualified RPM recovery/critical-log supervisor, stabilized worker, Ramp layout and four optional minimal views. It replaces two HUD executables and the five-file menu, placing Performance HUD directly under My Vehicle. The repaired handoff library, permanent enable and original configuration/firmware remain intact. The installer preserves all saved preferences and selects no new mode. Existing full-layout data fields remain stored while a minimal mode is selected.

Minimal views: Shift cue; Shift cue + Ramp; Speed only (MPH); Speed alert (MPH). Separate settings control pixel brightness (25–100%), cue/speed/alert colors, speed threshold (20–150 MPH), cadence (1 or 0.5 Hz), and 1–3 pulses. Existing shift enable, steady/flash and RPM threshold still apply. Speed alert is opt-in by selecting that view, uses the existing factory speed sample with original freshness, and has 3 MPH hysteresis. No new diagnostic owner is added. Brightness scales rendered pixels; it does not change factory HUD brightness.

Rollback restores the exact repaired public2.1.1 supervisor, worker and original Media/Radio menu. Only a newly selected unsupported style (4–8) returns to the captured compatible style or original absence. Other later settings, including minimal-display, remain preserved. Permanent enabled stays present throughout both directions.

## Offline preparation

`tools/prepare_minimal_upgrade.py --help` accepts the exact stabilization kit, qualified new worker/menu, retained runtime, combined qualification and a fresh output directory. It verifies pinned artifacts, target imports, installed rollback, runtime support and offline qualification before packaging. The private archive has verified readback and contains target-specific originals; it is not a public release ZIP.

From the prepared kit, these commands print plans only:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/minimal_menu_upgrade.py preflight --hud-kit hud-upgrade --package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py rollback --kit hud-upgrade --menu-package menu-upgrade
```

Do not use this package against any other baseline. Retained identities are not a fresh match to the currently installed files; the next session must perform that comparison before writes. Keep the package private because it includes target-specific original files and licensed sync support. This is not a public release archive.

## Short authorized car session

1. Pull all surviving logs first through the established access workflow. Verify parked state, the repaired installed contract (`verify_installed_v241_handoff_baseline.py`), production menu/runtime, permanent enable, fault state, saved settings, storage and advancing RPM/heartbeat. Do not restart before collecting logs or clear a new fault to force an upgrade.
2. Stage the exact worker/supervisor pair and rollback; run the existing staged loader/encoder and diagnostic-logging checks before stopping the HUD. Stage the exact menu using the already reviewed storage-permission procedure. Menu tools do not remount storage. Preserve unrelated plugins.
3. Cooperatively `freeze` and prove cleanup. `switch` captures the eight current saved preferences (including an absent minimal-display file) and permanent-enable state in an owned snapshot before replacing the matched worker/supervisor pair. An interrupted/foreign snapshot is not overwritten. Activation refuses a settings mismatch.
4. Activate the companion menu while the HUD remains inhibited. Verify exact original menu recovery, restore read-only storage, then use normal HUD **`activate --menu-package menu-upgrade`**. Permanent `enabled` stays present throughout; there is no one-boot trial or deferred permanent-save step. `arm` is not part of this workflow.
5. Perform one ordinary owner-operated iDrive restart. Verify candidate hashes, health and advancing RPM/heartbeat, then run the read-only `verify-settings` phase **before changing menus**. Confirm normal HUD return and retained settings. Select Shift cue + Ramp through My Vehicle → Performance HUD → Dashboard style; verify a minimal view and return to the preferred view. Any owner change after this point is intentional; do not reset it to make the earlier snapshot match.
6. Save the short acceptance results and logs, close access and disconnect. No five-minute stability test or full reinstall is required by this kit. Vehicle execution, visual acceptance and restart remain unperformed until that session.

All controller execution requires explicit `--execute`, a verified existing connection, new evidence output and current session authorization. The offline preparation is not authorization to deploy, restart or reconnect unattended.

## Recovery

Preserve logs and prove a clean stop before recovery. Keep the transaction's own inhibition; do not clear an unrelated fault. Restore the exact original menu first using `minimal_menu_upgrade.py rollback`, then restore read-only storage. Run HUD `rollback` with the same companion package. It checks the restored menu/runtime, maps an unsupported style 4–8 back to the captured compatible layout, restores the exact repaired 2.1.1 worker/supervisor pair and retains permanent enable. Unknown files, partial snapshots or ambiguous temporary settings files stop recovery for review. Existing rollback stages and raw evidence are retained.

No receiver code, firmware, startup file or installed preferences were changed while preparing this kit. Offline tests model process health and filesystem operations; they do not prove QNX power-loss behavior or candidate worker/supervisor execution on the head unit.
