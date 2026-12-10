# Next car session: Ramp upgrade from repaired public 2.1.0

**Deployment stays on hold pending stability evidence and a separately authorized session.** The [handoff repair](HANDOFF-REPAIR-INSTALLED-2026-12-09.md) is installed, with owner-confirmed HUD return after restart. Post-restart machine health and road endurance remain unverified. This replacement Ramp kit preserves that repair in both upgrade and rollback. The 9 December Ramp archive is historical and must not be used against the repaired car.

This is an offline-prepared, reference-car kit. Its baseline is public 2.1.0/internal 2.4.1 plus revision **handoff-20261209**. The candidate remains **2.4.2-ramp** internally; no new public release is assigned. It reuses the exact tested Ramp worker/menu binaries and pins their original compiled-source commit. It separately retains the repaired supervisor and handoff library; it does not pretend the older Ramp worker was compiled from today's entire source tree.

## Changes and preservation

The upgrade replaces the worker and the five-file native menu package. The repaired supervisor and handoff library, permanent startup token, factory configuration and receiver firmware stay unchanged. It preserves dashboard on/off, shift enable/mode/RPM, current layout, base color and the complete metric/warning-color profile. Ramp is added as an option; the installer does not select it or reset any preference.

Rollback returns to the repaired 2.1 baseline: the exact prior worker/menu with the repaired supervisor and hook still intact. It cannot reinstate the pre-repair pair. Only if the owner selected Ramp after upgrading does rollback restore the pre-upgrade compatible layout (or its original absence). Other settings retain the owner's current values. The selected Ramp value remains saved in the transaction evidence. A changed/unknown layout or incomplete snapshot is refused, not guessed.

Worker: `a263da70d22038c13fa303006c5b3ce6eb1963e76efffaac3269b6a9a4c24786`.
Rollback 2.1 worker: `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`.
Supervisor preserved: `29e7e82a480877ef97478612d4db302c1705b4d7266a65be8e81fda355b3a6cf`.
Handoff library preserved: `e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676`.

## Offline preparation

`tools/prepare_ramp_upgrade.py --help` describes the required exact private inputs: the factory-correction kit, `--handoff` repair kit, Ramp menu/worker, prior Ramp qualification outputs, retained runtime libraries and a fresh output directory. Preparation checks the original compiled source identities at `e1bcb53e2919564aad46832c80825136f9d99f38`, native menu/receiver evidence, target imports and exact artifact hashes. It creates `hud-upgrade`, `menu-upgrade`, qualification records, checksums and a private ZIP with verified readback. No connection is opened. The manifest identifies the repair revision and both protected component hashes explicitly; old or mixed repair bytes are refused.

From the prepared kit, these commands print plans only:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/ramp_menu_upgrade.py preflight --hud-kit hud-upgrade --package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py rollback --kit hud-upgrade --menu-package menu-upgrade
```

Do not use this package against any other baseline. Retained identities are not a fresh match to the currently installed files; the next session must perform that comparison before writes. Keep the package private because it includes target-specific original files and licensed sync support. This is not a public release archive.

## Short authorized car session

1. Pull all surviving logs first through the established access workflow. Verify parked state, the repaired installed contract (`verify_installed_v241_handoff_baseline.py`), production menu/runtime, permanent enable, fault state, saved settings, storage and advancing RPM/heartbeat. This also finishes the handoff repair's outstanding post-restart machine check. Do not restart before collecting logs or clear a new fault to force an upgrade.
2. Stage the exact worker/rollback; run the existing staged loader/encoder and diagnostic-logging checks before stopping the HUD. Stage the exact menu using the already reviewed storage-permission procedure. Menu tools do not remount storage. Preserve unrelated plugins.
3. Cooperatively `freeze` and prove cleanup. `switch` captures the seven current saved preferences and permanent-enable state in an owned snapshot before replacing the worker. An interrupted/foreign snapshot is not overwritten. Activation refuses a settings mismatch.
4. Activate the companion menu while the HUD remains inhibited. Verify exact original menu recovery, restore read-only storage, then use normal HUD **`activate --menu-package menu-upgrade`**. Permanent `enabled` stays present throughout; there is no one-boot trial or deferred permanent-save step. `arm` is not part of this workflow.
5. Perform one ordinary owner-operated iDrive restart. Verify candidate hashes, health and advancing RPM/heartbeat, then run the read-only `verify-settings` phase **before changing menus**. Confirm normal HUD return and retained settings. Select Ramp through Media/Radio → Performance HUD → Dashboard style to check the new option. Any owner change after this point is intentional; do not reset it to make the earlier snapshot match.
6. Save the short acceptance results and logs, close access and disconnect. No five-minute stability test or full reinstall is required by this kit. Vehicle execution, visual acceptance and restart remain unperformed until that session.

All controller execution requires explicit `--execute`, a verified existing connection, new evidence output and current session authorization. The offline preparation is not authorization to deploy, restart or reconnect unattended.

## Recovery

Preserve logs and prove a clean stop before recovery. Keep the transaction's own inhibition; do not clear an unrelated fault. Restore the exact original menu first using `ramp_menu_upgrade.py rollback`, then restore read-only storage. Run HUD `rollback` with the same companion package. It checks the restored menu/runtime, maps an unsupported Ramp choice back to the captured compatible layout, restores the exact 2.1 worker and retains permanent enable. Unknown files, partial snapshots or ambiguous temporary settings files stop recovery for review. Existing rollback stages and raw evidence are retained.

No receiver code, firmware, startup file or installed preferences were changed while preparing this kit. Offline tests model process health and filesystem operations; they do not prove QNX power-loss behavior or candidate worker execution on the head unit.
