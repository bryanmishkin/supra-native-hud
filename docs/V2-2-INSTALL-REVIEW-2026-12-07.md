# V2.2 installation candidate and repaired-V2.1 recovery

This is the reference car's **offline preparation**, not an installed release. The bundle contains the V2.2 supervisor/worker, exact repaired-V2.1 rollback, and a separate five-file native Performance HUD menu. Installed V2.1, startup files, receiver firmware and V4 remain unchanged.

The selected menu entry is **Media/Radio → Performance HUD**. It provides Performance dashboard On/Off, Enable shift light, Flash shift light, and a rotary RPM control (1000–7000, step100). Turning saves immediately; press finishes; Back returns. These are settings for our application, not ECU limiter changes. The [combined verification report](V2-2-MENU-HUD-COMBINED-2026-12-07.md) separates actual native menus and receiver frames from simulated telemetry and the disclosed preference-file bridge.

## Exact contents and boundaries

| Part | Change | Recovery |
| --- | --- | --- |
| HUD | Replace only `supra-resident-qnx` and `supra-standalone-parked-qnx` under the existing application directory | Existing inhibited transaction restores the exact repaired V2.1 pair; all15 baseline identities remain pinned |
| Menu | Add only five files in `/opt/hmi/ID5/data/ro/Plugins/SupraV22Settings` | Verify the complete inventory and hashes, then rename this owned directory outside `Plugins`; no factory package is removed |
| Preferences | The menu saves the four existing application preference files | Retain them and diagnostic history; do not erase or manufacture defaults during rollback |

Production menu SHA-256: `f3bc8195f1c62855fcb3608be58975d8639e4bf69b612fd89ab5896bbfce2512`. This is the uninstrumented library, not the emulator rehearsal. The licensed QNX build/static ABI audit is reused without recompiling unchanged application code. The combined four-control test used an instrumented copy of the production callbacks. A separate fresh emulator then loaded these exact five production files, with no added rehearsal events: the native Media/Radio entry, rotary adjustment from 6500 to 6700 RPM, Back/reopen retention and return to Media all passed. A physical load of this package has not occurred.

Physical installation follow-up on 7 December: the reference car lacks the optional `Plugins` directory and the shell `id` command. The corrected controller uses `pidin users`, verifies the parent filesystem, and creates only the missing discovery directory during inhibited activation. Rollback retires the exact package and leaves that empty parent; it never removes a factory directory. Nineteen host observer/transaction controls now pass.

The menu transaction stages outside the discovery directory. It refuses an unexpected runtime, existing destination, incomplete stage, changed payload, symlink, extra file, or unrecognized HUD state. Activation requires the V2.2 pair already switched under the existing verified inhibition marker. It cannot clear a fault, arm the HUD, alter coding/startup, remount storage, or restart a service. Only one installer may operate on this package: the QNX shell move has a checked absent destination, not a cross-process no-replace primitive.

The native loader discovers the directory during normal HMI startup. Renaming the directory for rollback prevents subsequent discovery; it does **not** unload an already running plugin. The owner's normal restart remains necessary. Retired package bytes and staging evidence persist outside `Plugins` for recovery. A successful capture or consumed trial token does not remove them.

## Before any installation writes

1. Preserve surviving V2.1 logs. Verify the current repaired baseline, progressing RPM/heartbeat, no unresolved fault, and normal displays using the existing connection/workflow.
2. Run the menu's read-only preflight. It reads the actual HmiMain3D and AppFramework bytes, records mounts/free space, resolves the plugin parent's physical path, and requires the new destination/stage/retired paths absent. Expected hashes are in `native-menu/menu-install.json`.
3. Review fresh filesystem and HMI process ownership evidence. Verify plugin discovery/storage permissions and the persistent preference directory for the actual HMI identity. Retained emulator `/var` access is not a fresh physical permission check. Confirm space for both staged binaries, rollback, menu and the bounded16-session archive with its8MiB reserve.
4. **If the plugin storage is read-only, stop before menu staging.** The retained NBT-AAD reference uses an explicit filesystem remount; this kit does not perform one. A separately reviewed temporary mount change and restoration would be required after identifying the actual mounted filesystem/options. Do not infer writability from the directory name `ro`, or remount a guessed device.

These are the remaining target-specific prerequisites. No new compiler, protocol research, firmware download or receiver change is required for this V2.2 candidate. The exact filesystem result cannot be established offline.

## Authorized parked trial sequence

From the bundle root, both controllers default to **offline plans** unless `--execute` and an existing verified SSH socket/new evidence directory are supplied:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/v22_menu_install.py preflight --hud-kit hud-upgrade --package native-menu
```

After the fresh checks and authorization: stage the HUD rollback/candidate first, then stage the menu. For menu writes the controller also requires `--writable-plugin-storage-reviewed`; this records a review prerequisite, not proof of writable target storage. Do not run another plugin installer concurrently.

Then use the established HUD phases: `freeze` (independent clean-stop evidence), `switch` while inhibited, menu `activate`, HUD `arm` one boot, and the owner's usual normal iDrive restart. Stage/activate are separate so partial uploads cannot be discovered as a complete menu. No tool in this bundle performs the restart.

Check the new diagnostic self-check and valid trip journal first, since malformed target logs caused the earlier V2.1 repair. Check N/R/1–6 against the cluster while parked. Check numeric boost when fresh, clear expiration/recovery when unavailable, and absence of logging failures. The revised retention keeps16 resident sessions, not a guarantee of16 drives.

Open the actual Media/Radio entry using the physical knob. Verify all four controls write the correct values and change HUD behavior, including clean dashboard withdrawal and return. Confirm normal radio/navigation priority and return. Do not demand high RPM or loaded boost while parked; threshold/flash pixels were tested with simulated RPM offline. Restore dashboard On before the existing running-worker health/acceptance check; intentionally Off is not a healthy *running-worker* acceptance state.

Collect evidence, complete the existing acceptance interval, and commit only after the owner's visual acceptance. A further normal restart must restore the chosen preferences and updating HUD. Full head-unit reboot persistence, physical knob behavior and long-drive boost reliability remain vehicle checks; successful application restarts in the emulator do not replace them.

## Recovery

Before an unsuccessful-trial rollback, collect logs and establish the existing proven clean stop/inhibited state. Run menu `rollback` **before** the HUD pair's `rollback` removes the inhibition marker. Menu rollback moves the complete, hash-matched five-file package to `.supra-v22-menu-retired-<manifest-id>` outside `Plugins`. The existing HUD rollback restores the exact repaired V2.1 pair and prior activation. The owner then performs the normal restart and verifies V2.1.

Unknown content or uncertain cleanup is retained for review, never overwritten/deleted. An incomplete menu stage remains outside discovery. No `rmdir`, target `printf`, broad recursive deletion, process injection, coding change or service reset is required by the menu transaction. Logs, preferences and retired menu files remain available.

## Offline verification

`tests/test_v22_menu_install.py` exercises actual host files, interrupted staging/rename/sync, replayable rollback, unexpected files, symlinks and version/inhibition gates. Its shell control executes exclusive writes, inventory and checked renames through the actual backend command builder. These are host tests, not QNX permission/mount qualification. The existing repaired-V2.1/V2.2 upgrade tests remain separate.

`prepare_v22_install_bundle.py` refuses missing combined or exact-production evidence, mismatched five-file identities and the wrong production library, verifies the pinned HUD kit, and generates complete hash manifests. No files from the instrumented HMI root, graphics/input emulator accommodations or experimental receiver copies are included in the installable menu.
