# Upgrade to Supra Performance HUD 2.0

Public **2.0.0 = internal V2.3**. The reference car already runs this build permanently. Its restart verification is complete; it does not need a full reinstall, rearm or version-name change.

## Select the correct path

| Installed state | Required path |
| --- | --- |
| Exact internal V2.2 baseline with matching menu/runtime/rollback | Current paired HUD + menu upgrade, described below |
| V1, V2.1, a different binary revision or another vehicle | Prepare a kit for that exact baseline; do not reuse V2.2 hashes or bypass checks |
| Internal V2.3, healthy and permanently enabled | No upgrade needed for the public 2.0 name |
| Exact V2.3 files but missing permanent enable | Diagnose activation state; the narrowly scoped persistence recovery is distinct from reinstalling |
| Unknown files, faults or uncertain cleanup | Preserve evidence and resolve the mismatch before mutation |

## Prepare offline

Use the [v2.0.0 source](https://github.com/bryanmishkin/supra-native-hud/tree/v2.0.0) and a verified private kit, with exact old/new worker and resident, exact five-file old/new menu, target runtime identities, profile and recovery data. The public runtime ZIP supplies the new application/menu payloads, **not** the private baseline/rollback kit.

The current controller is [tools/v2_upgrade.py](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/tools/v2_upgrade.py), with the separate [menu controller](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/tools/v23_menu_upgrade.py). Previously frozen private archives may contain the older automatic trial flow. Use the current verified controller supplement; do not silently change an archived kit's recorded identity.

The [detailed internal kit instructions](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-INSTALL-KIT-README.md) define the supported layout: `hud-upgrade/v1` is exact V2.2 rollback; `hud-upgrade/v2` is the V2.3 candidate; `menu-upgrade` holds the corresponding menus. Those names are internal contracts, not public release numbers.

## Normal permanent upgrade

1. **Collect first.** Preserve surviving logs; compare all 15 installed/configuration identities, the complete menu and HMI/framework identities. Check fresh storage/permissions. Unexpected bytes stop the transaction.
2. **Stage and freeze.** Stage both candidates. Cooperatively stop the HUD and require verified display cleanup before switching. No factory service restart is part of this step.
3. **Switch under inhibition.** Replace the exact HUD pair and menu while the transaction's owned `disabled` marker prevents partial startup. Retain the original `enabled` bytes and both rollback sets. Menu replacement is two guarded renames, not an atomic exchange; recover a missing discovery directory before any restart.
4. **Activate permanently.** Restore read-only menu storage, verify candidate/menu/runtime/rollback bytes, then use HUD `activate` with the menu package. It clears only the exact transaction-owned inhibition. Permanent enable is already retained; there is no deferred commit needed to make the normal upgrade persist.
5. **Verify one normal restart.** Record a short read-only health/progression check and the owner's visible updating HUD. Further endurance work is a separate task. Do not silently turn this into another temporary trial or repeated full install.

The controller defaults to an offline plan. These examples, from a prepared private kit, do **not** connect or install:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/v23_menu_upgrade.py preflight --package menu-upgrade --hud-kit hud-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
```

Use the tool's `--help` and the kit's recorded connection/evidence arguments for a separately authorized execution. These examples are not a complete blind deployment script. Normal HUD phases are `preflight`, `stage`, `freeze`, `switch`, `activate`, `collect` and `verify-candidate`. Explicit research trials require `arm --temporary-trial` and retain separate acceptance/commit requirements.

## Interrupted transaction and rollback

Leave an incomplete swap inhibited. Read the saved phase and exact installed bytes before retrying; an absent response does not prove an operation failed. Lost activation replies are resolved by exact readback/retry, not reinstallation or rearming.

Restore the **exact menu first**, then the exact HUD pair, and verify both plus the permanent-enable state before clearing the owned inhibition. Preserve preferences, logs, private profile, original startup and firmware. Unknown faults/tokens are refusal conditions; do not delete them to force startup. Retired candidate files remain available for recovery.

The [permanent-upgrade engineering report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/PERSISTENT-UPGRADES-2026-12-08.md) documents injected failures and lost replies. These host tests do not guarantee filesystem durability under arbitrary power loss. The [completed reference correction](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-PERMANENT-2026-12-08.md) required no reinstallation and preserves the exact V2.2 rollback.
