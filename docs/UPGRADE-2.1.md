# Upgrade to Supra Performance HUD 2.1.0

Public 2.1.0 is internal 2.4.1. The release contains the exact reference-installed worker `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488` and production2.1 menu. An installation with those bytes already has this release; no reinstall or rearm is needed.

## Match the baseline

| Installed version | Preparation |
| --- | --- |
| Exact public 2.0.1/internal 2.3.1 | Direct worker/menu upgrade below |
| Earlier public 2.0/internal 2.3 or V1 | Requires a separately matched private upgrade kit; do not install a withdrawn intermediate just to satisfy a hash check |
| Unreleased internal 2.4 candidate | Existing `prepare_v241_upgrade.py` correction; worker-only, existing2.1 menu verified unchanged |
| Exact internal 2.4.1 | Already current |
| Unknown files, fault or uncertain cleanup | Preserve logs; resolve the mismatch before writing |

## Prepare the direct 2.0.1 upgrade offline

Download both ZIPs and the checksum file from [2.1.0](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.0). Verify with `shasum -a 256 -c SHA256SUMS.txt`, then extract. Python 3 and `pyelftools` are required for preparation. From the extracted Upgrade-Tools folder:

```sh
python3 tools/prepare_release21_upgrade.py \
  --baseline /path/to/private/2.0.1-kit \
  --menu /path/to/Supra-HUD-2.1.0-Runtime/menu/SupraV22Settings \
  --worker /path/to/Supra-HUD-2.1.0-Runtime/runtime/supra-standalone-parked-qnx \
  --runtime /path/to/retained/target-runtime-libraries \
  --output /path/to/new/private-2.1-kit
```

The baseline is your existing private 2.0.1 kit containing `manifest.json`, `v1`, `v2`, `unchanged-menu` and pinned sync support—not the old public Runtime ZIP. Preparation verifies all baseline bytes, the released worker, both menus and target imports. It creates `hud-upgrade` and `menu-upgrade`, retaining exact prior worker/menu recovery. Factory inputs stay private. It opens no target connection and refuses existing output.

The tools' `--help` describes each phase. These commands only print offline plans:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/v24_menu_upgrade.py preflight --hud-kit hud-upgrade --package menu-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
```

## Authorized parked transaction

1. Save surviving logs first. Verify the exact current worker/menu/runtime, fault state, settings, permanent enable, storage and advancing RPM/heartbeat through already authorized access.
2. Stage the exact worker and rollback. Run staged loader/encoder and diagnostic-logging self-checks before stopping the active HUD.
3. Stage the five-file menu using the existing reviewed storage-permission procedure. Menu tools do not remount storage. Preserve unrelated plugins and all saved preferences, including any `display-profile-v21`.
4. Cooperatively `freeze`; prove withdrawal and cleanup. `switch` changes only the worker while the transaction's own inhibition remains. Supervisor bytes are unchanged.
5. Activate the companion menu while inhibited; verify the exact old menu backup. Restore read-only protection before HUD activation.
6. Use HUD **`activate --menu-package menu-upgrade`**. It preserves permanent `enabled`, verifies worker/menu/read-only protection and removes only its owned inhibition. Do not use a one-boot `arm`/trial or clear unrelated faults.
7. Perform one ordinary owner-operated restart; verify exact identities, settings, advancing RPM/heartbeat, visible readings and menu behavior. Preserve evidence, close access and confirm an ordinary cold start without ENET. Road testing is a separate qualification.

Execution requires explicit `--execute`, an established verified SSH connection and new evidence directories. There is no firmware flash, startup-file replacement or automatic factory-service restart in this upgrade.

## Exact recovery

Keep the private kit and installed rollback stage. After a failed or interrupted transaction, inspect actual bytes before retrying. Preserve logs and prove cleanup; never remove an unknown fault marker.

For a combined 2.0.1 upgrade, **restore the original menu first**, while inhibited, using the same companion menu package's rollback. Restore read-only protection, then invoke HUD `rollback --menu-package menu-upgrade`. The controller refuses to re-enable the old worker before its original menu is verified. Settings and permanent enable are retained. A recovery to2.0.1 is an emergency return to known prior bytes; it retains that version's diagnostic limitation and is not a recommended new installation.

For the internal 2.4 worker-only correction, the menu is unchanged and must pass its unchanged-menu verification on both upgrade and rollback. Do not substitute the combined menu package for that path.
