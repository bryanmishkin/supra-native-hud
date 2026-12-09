# Public 2.1 candidate — reference-car upgrade kit

This is an offline-prepared **public2.0.1/internal2.3.1 → public2.1/internal2.4 candidate**, not a published release or an installation record. It contains the exact tested worker and uninstrumented native menu, plus the exact installed2.0.1 worker/menu rollback. The resident, startup configuration, factory firmware, profile, launchers and six saved legacy preferences remain unchanged. A new `display-profile-v21` holds field and warning-color selections; rollback retains that file and2.0.1 ignores it.

Included changes: shared diagnostic retry/backoff and reply validation; ten selectable numeric readings; thirteen base colors and independent colors for three restored high-RPM tach bands; tach fill ending at7,000RPM independently of the shift threshold; retained10ms RPM response pacing. These changes do not establish the cause or elimination of the current trip's reported blackouts or prolonged gateway refusal.

## Qualification and remaining gates

The native HMI accepted the exact production menu through ordinary controller input and retained choices on page reopen. The combined native-menu-to-stock-receiver test also passed complete230×36 frame correspondence, both application-process restarts and exact whole-display cleanup, using a disclosed read-only preference bridge, host worker and simulated telemetry. Separate recovery and transaction failure tests passed. Worker/menu target compilation and ABI/import checks are separate evidence. This candidate worker has not executed on the physical QNX head unit; its runtime self-checks remain required before freezing the installed HUD. Emulator process restart is not a physical head-unit reboot.

The kit is private: rollback contains reference configuration/profile evidence. Do not publish it as a general download. `SHA256SUMS` covers every member except other checksum lists; each component has its own list. Do not regenerate the menu ZIP files or substitute a newer build without requalification.

## Next connection: logs first

With separate authorization and the existing parked-car workflow, preserve **all surviving** active/previous journals, sixteen trip slots, boost-error rotations, resident/worker results, fault state, identities and clock anchors before stopping or restarting anything. Include approximate owner-clock windows **4:50,5:18 and5:19 on8December**. Do not assume these are process crashes or that factory speed disappeared. Record overwritten/unavailable evidence explicitly. The new `collect-baseline` phase reads logs against the pinned installed identity without requiring a healthy worker or changing files; it is not a replacement for missing fault/process/clock evidence in the existing full read-only collector.

Then check current installed files, settings, enable/fault state, normal RPM/heartbeat and menu filesystem permissions. A changed baseline, pending fault, stale heartbeat or uncertain cleanup requires diagnosis; do not erase the state to make an upgrade pass.

## Offline inspection

From the kit root, these commands validate packages and print plans only:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
python3 hud-upgrade/tools/v24_menu_upgrade.py preflight --hud-kit hud-upgrade --package menu-upgrade
```

No command here opens a vehicle connection. Execution is a distinct opt-in requiring the previously verified connection and new evidence directory. Tools never remount storage or restart services. One installer only; QNX directory moves do not provide a cross-process installer lock.

## Authorized upgrade sequence

1. Save logs and verify exact installed2.0.1 identity, all six settings, permanent enable, fault state and current menu/runtime. Preserve any existing new profile too.
2. Stage the worker and exact rollback, run its existing logger/diagnostic loader self-checks using isolated disposable test paths, and retain the results **before freezing the running HUD**. Menu static/native-emulator proof does not replace the physical loader check. Do not run a competing telemetry collector.
3. Stage the exact menu under the established separately reviewed writable-storage procedure. `v24_menu_upgrade.py` requires that review and does not remount. Preserve all unrelated plugins.
4. Cleanly freeze using the existing supervisor; prove withdrawal and cleanup. Switch only the worker while the transaction's owned inhibition remains. The resident is byte-identical and is not replaced.
5. Activate the five-file menu transaction while inhibited. Verify candidate menu and exact backup; restore filesystem read-only protection.
6. Use HUD **`activate` with `--menu-package menu-upgrade`**, never `arm` or the historical five-minute trial/commit path. It verifies both packages, the saved/live permanent enable and read-only menu storage before removing only its own inhibition. No startup file is edited.
7. Owner performs one normal iDrive restart. Check exact candidate identities, advancing RPM/heartbeat, visible normal HUD and retained settings. Briefly confirm the changed menu controls; no automatic five-minute endurance test. Preserve the resulting logs and close access.

Full per-metric timing is an opt-in diagnostic build/runtime mode; the preserved resident does not set `SUPRA_V21_METRIC_TIMING`. This upgrade does not silently enable it or promise an end-to-end latency measurement. Ordinary installed logging remains active.

## Exact rollback

Preserve logs, cleanly stop and verify withdrawal first. While inhibited, use the **same new menu package's `rollback` phase** to restore the exact old five-file menu. Restore read-only protection, then use HUD **`rollback --menu-package menu-upgrade`**. The new controller refuses to restore/re-enable the old worker before its original menu is verified. It restores2.0.1 and preserves permanent enable and all preferences. Retired candidate/stage directories remain for evidence; no broad cleanup or startup edits occur. An interrupted transaction remains inhibited until exact-owned recovery is complete. Do not clear an unknown marker or replace unknown bytes.

After an authorized rollback, one owner-operated restart and exact health/visual verification establish recovery. Offline tests cannot establish that physical outcome in advance.
