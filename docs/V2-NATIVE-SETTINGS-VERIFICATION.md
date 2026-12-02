# Native settings verification — 2 December 2026

The compiled ARM settings plugin now runs through captured head-unit framework code offline. This strengthens the previous host mocks; it does not establish that iDrive has loaded or displayed the XML settings page.

## Executed evidence

`tools/verify_v2_native_framework.py` executes these original ARM paths:

- HmiMain3D loader entry validation at `0x24f5f14`: valid plugin information follows the ready branch; absent symbol, absent create and absent destroy follow rejection branches.
- HmiMain3D factory-call block at `0x24f3ce4`: invokes the compiled plugin's exported create pointer and stores its returned object at manager offset `0x64`.
- Compiled plugin create: preserves the complete native 43-word vtable, including its last slot, and replaces only this object's init/finalize callbacks.
- Native framework handler registration and hash maps, action dispatch (`invokeCommand`), event dispatch (`handleEvent`), and Parcel boolean decoding.
- Compiled plugin init, focus and finalize: all 256 boolean bytes, focus gain/loss, empty payload, wrong state/type, commands before focus, unknown action, and delayed callbacks after finalization. Empty focus payload revokes focus; unrelated events preserve existing focus.

The emulated allocator, integer divide helper, memory utilities, BasicString constructor/destructor, PluginApp constructor/object state, missing preference file and model delivery are explicit fixtures. The actual native map/slab allocator, lookup, delegate dispatch and boolean decoder execute; target functions are not replaced by host assertions. Unknown external calls and instruction-budget exhaustion fail the test.

The constructor fixture means this is **not full plugin construction or page loading**. The loader test starts with a resolved pluginAppInfo pointer: dlopen/dlsym, manifest discovery, XML parsing, entry insertion, RHMI delivery and physical controller events remain unexecuted. No visible native-page screenshot is claimed. Successful preference writes remain covered by the separately rerun host ASan/UBSan test and prior worker/receiver bridge proof, not this ARM run.

Private receipt: `outputs/v2-native-framework-2026-12-02/result.json` records SHA256 identities, native branch destinations and all substituted boundaries. HmiMain3D is pinned to `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935`. Plugin is the unchanged December 1 binary `444bfb187535874cca7341ab97437ff3c0bddec5593d05df261d6ec300e0708b`.

From the workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/verify_v2_native_framework.py \
  --runtime outputs/car-session-return/runtime \
  --plugin outputs/v2-native-settings-target-2026-12-01/libSupraV2Settings.so \
  --hmi outputs/continuous-live-2026-11-16/HmiMain3D
```

No target connection, firmware change, installed V1 change or new target binary occurred.

## Exact remaining settings acceptance sequence

This sequence is ready as an acceptance specification, **not an admitted installation script**. The unresolved prerequisite is loading the separate plugin through this head unit's supported discovery path with a captured original-state/rollback record. The reference project uses the boot-scanned `/opt/hmi/ID5/data/ro/Plugins/<Name>` tree and coding prerequisites; this is not evidence of RAM-only loading on this car. Do not silently replace an existing plugin, change coding, remount a filesystem, or edit V1 startup to obtain loading. The existing RAM HUD test remains independently runnable.

Once a separately verified loading procedure is available, collect the following in order:

1. Verify unchanged V1 hashes and advancing samples using the current preflight. Record original plugin-directory existence, manifest discovery state and HMI logs before staging. Reject any pre-existing `SupraV2Settings` destination rather than overwriting it.
2. Prepare the private RAM preference directory `/tmp/supra-v2-settings` with mode0700 and a regular owner-only `shift-mode` file containing exactly `steady\n`. Record its original existence; never replace unknown files.
3. Load only the audited settings package. Capture loader acceptance, XML/resource admission and init. Confirm one **Performance HUD** entry, state10, checkbox64, model34, action24. Entry placement/focus IDs32754 and2270 are candidates, not car-verified facts. V1 continues unchanged for this page-only test; the plugin performs no HUD drawing.
4. Enter the page: capture state10/type1 focus=true and model34=false. Press once: action24, model34=true and exact `flash\n`. Press once again: model34=false and exact `steady\n`.
5. Leave using normal Back: capture focus=false. Operate the controller elsewhere: the preference must not change and ordinary controls must work. Re-enter: checkbox matches the saved value. Repeat three enter/leave cycles and confirm one action per press.
6. Unload through the verified loader lifecycle, capturing finalize. Confirm entry removal, no further preference changes, normal factory controls and unchanged/advancing V1. Do not fabricate or inject controller events on the car to simulate these observations.
7. Only after the page test passes, run the separately bounded V2 HUD test and preference bridge. The existing runner uses explicit `--shift-mode`; its current CLI does not automatically install the plugin or wire the native preference environment. That connection is a separate remaining staging step. Do not call the native menu car-ready until it is verified.

## Cleanup and return

For the settings page test, withdraw its registration through the verified loader lifecycle before removing files. Restore only the recorded registration change, remove only the newly staged plugin files with matching test hashes, and verify the original directory state. If unloading is not supported, first restore discovery state and use the usual normal iDrive restart, then verify the plugin is absent. Never remove a shared plugin directory or replace factory registration wholesale.

After the plugin has stopped, remove only the test-owned `shift-mode` and this process's `.new.PID` temporary file; remove the private directory only if empty and created by this test. Preserve logs before cleanup. A normal restart must leave the original V1 visible and updating, with all installed-file hashes unchanged. A merely visible page or successful loader return is not enough.

For the HUD test, use the current `outputs/v2-settings-car-kit-2026-12-01` with [the exact bounded sport procedure](V2-SPORT-CAR-TEST.md) and [pause/return commands](V2-CAR-TEST.md). Verify owned-resource withdrawal and visually clear displays at timeout; normal restart plus `verify-v1 --v1-visible` confirms return. Never run V1 and the experimental HUD worker simultaneously. Do not raise stationary RPM to trigger the shift light.
