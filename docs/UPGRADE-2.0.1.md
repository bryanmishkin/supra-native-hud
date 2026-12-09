# Upgrade public 2.0 to 2.0.1

**Withdrawn:** compiled2.0.x downloads are no longer published because boost/gear could remain unavailable without ENET. Use [2.1.0](RELEASE-2.1.md). This document is historical; private recovery and source tags remain.

Public **2.0.1 = internal 2.3.1**. This patch replaces only the worker on the exact accepted public 2.0/internal 2.3 installation. Menus, supervisor, startup files and all saved preferences remain unchanged. The reference car has completed this upgrade and one normal restart; do not repeat it on that car.

## Choose the matching path

| Installed state | Action |
| --- | --- |
| Exact healthy, permanently enabled public 2.0/internal 2.3 | Use the prepared worker-only transaction below |
| Already internal 2.3.1 | Verify identity if necessary; no reinstall or rearm |
| V1, V2.1, internal V2.2 or another revision | Prepare a baseline-matched upgrade; this patch refuses those baselines |
| No HUD installation | Use [fresh-install prerequisites](INSTALL-2.0.1.md); this patch is not a base installer |
| Unknown bytes, active fault or uncertain cleanup | Preserve evidence and resolve the mismatch before changing files |

## Prepare offline

Download and verify both 2.0.1 ZIPs against `SHA256SUMS.txt`. The Runtime ZIP supplies the exact new worker and unchanged menus/support. The Upgrade-Tools ZIP supplies the current preparation/controller sources and their local documentation; Python 3 is required, with `pyelftools` for target ABI analysis. The [v2.0.1 source tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.0.1) contains the same tools.

Retain the exact private released-2.0 HUD kit, unchanged production menu package and captured target runtime libraries. The public ZIPs do not contain those factory inputs or the private profile. Existing private archives remain immutable; generate a new private output instead of changing their manifests. From the extracted Upgrade-Tools directory, this preparation is offline and refuses an existing output:

```sh
python3 tools/prepare_v231_upgrade.py \
  --baseline /path/to/private/released-2.0/hud-upgrade \
  --menu /path/to/private/released-2.0/menu-upgrade \
  --worker /path/to/Supra-HUD-2.0.1-Runtime/runtime/supra-standalone-parked-qnx \
  --runtime /path/to/retained/target-runtime-libraries \
  --output /path/to/new/private-2.0.1-kit
```

The prepared kit verifies the exact prior 15-file contract, static dependencies and menu identity; it includes exact old/new worker/resident, a pinned sync utility and unchanged-menu verification inputs. Its historical `v1` and `v2` directory names mean internal 2.3 rollback and internal 2.3.1 candidate. A preparation manifest's candidate labels are not proof of installation. Keep its recorded bytes unchanged.

## Authorized parked upgrade

1. Pull surviving logs first. Verify the current identity, menu/runtime, activation/fault state, free space, and advancing RPM/heartbeat. Save all six preferences and permanent-enable bytes.
2. Stage the new worker and exact old rollback. Execute the staged worker's loader/encoder and boost-diagnostic self-checks before pausing the active HUD.
3. Use the existing clean `freeze` and confirm display withdrawal. Preserve permanent enable while the transaction's owned inhibition prevents partial startup.
4. `switch` replaces only the changed worker. Use `activate --menu-package <kit>/unchanged-menu` to verify the existing menu and read-only filesystem and remove only the owned inhibition. **Do not stage/install the menu, arm a one-boot trial, or clear an unrelated fault.**
5. Verify settings and permanent enable, perform one normal owner-operated iDrive restart, then check exact new worker identity, advancing RPM/heartbeat and the owner's visible HUD. Disconnect when complete; an endurance session is separate.

The tools default to an offline plan. These examples do not connect or install:

```sh
python3 tools/v2_upgrade.py preflight --kit /path/to/new/private-2.0.1-kit
python3 tools/v2_upgrade.py activate --kit /path/to/new/private-2.0.1-kit --menu-package /path/to/new/private-2.0.1-kit/unchanged-menu
```

Use `--help` and the existing verified connection/evidence arguments for an explicitly authorized execution. A plan or successful file copy is not runtime acceptance. No firmware/coding change or factory-service restart is part of this patch.

## Recovery

Keep the exact 2.0 worker in the private kit and transaction stage. If a reply is lost, inspect exact state before retrying; do not assume the operation failed. Unknown files/tokens remain refusal conditions. Use the controller's exact `rollback` only after verified owned cleanup/inhibition and baseline checks. This worker-only patch never changes the menu, so its rollback does not require reinstalling or replacing that menu. Preserve settings, logs and permanent enable throughout.

The original [2.0 release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.0) remains available. [Completed installation evidence](V2-0-1-INSTALLED-2026-12-08.md) is separate from [offline qualification](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/NEXT-V2-RPM-UPGRADE.md) and the [permanent-upgrade failure controls](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/PERSISTENT-UPGRADES-2026-12-08.md).
