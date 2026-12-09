# Supra Performance HUD 2.0

**Withdrawn:** compiled2.0.x downloads are no longer published because boost/gear could remain unavailable without ENET. Use [2.1.0](RELEASE-2.1.md). This document is historical; private recovery and source tags remain.

**Public release 2.0.0 is the exact internal V2.3 build.** Internal program, plugin and version names are retained to preserve the installed, tested bytes. This release does not rebuild the application or alter the vehicle.

[Release and compiled download](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.0)

## Included features

- Three selectable 230 × 36 HUD layouts: Wave, Converge and Orbit, with six tach colors.
- RPM, boost, factory HP/torque and the reference car's verified manual gear signal.
- Native **Media/Radio → Performance HUD** menus for dashboard On/Off, layout, color, shift-light enable, steady/flash and an RPM slider.
- Immediate shift assertion at the selected RPM, release-only hysteresis and independent flash timing.
- Factory navigation/radio handoff and automatic return, bounded diagnostic recovery, and improved multi-trip/error logging.
- Permanent startup. The current upgrade controller preserves permanent enable across normal upgrades; one-boot trials require explicit selection.

## Verification and limits

The reference vehicle is a 2026 GR Supra 3.0 Premium six-speed manual, NBTevo_T24081I, QNX 6.5 ARM32 little-endian. The exact resident, worker and production menu match the installed files. On 8 December the owner confirmed updating V2.3 after one ordinary iDrive restart, and the post-restart read-only check verified permanent enable, healthy ownership and advancing RPM/heartbeat. The car session is closed.

Native menu/paired receiver tests cover the three layouts, six colors, settings persistence and complete display cleanup with simulated telemetry. Earlier car sessions establish the manual gear mapping, menu controls and visual factory handoff/return. These are separate evidence scopes. This release does not claim extended road endurance, elimination of every boost dropout, compatibility with other vehicles, or full 408 × 132 rendering. No receiver firmware modification is included.

## Download contents

`Supra-HUD-2.0.0-Runtime.zip` contains eight application runtime components under `runtime/`, the exact five-file production plugin under `menu/SupraV22Settings/`, source-input provenance, a version/hash manifest, SHA-256 checksums and upstream notices/license. The top-level `SHA256SUMS.txt` checks the downloaded ZIP; the checksum file inside checks its contents. GitHub's automatic source ZIP is source code, not the compiled runtime package.

This is a runtime release, not a universal installer. A verified private drawing profile, target runtime audit, original startup configuration and target-specific rollback package are still required. Factory firmware/libraries, vehicle profiles/configurations, captures, credentials, SDKs and license material are excluded. Installation requires a separately authorized session; downloading this release does not change an installed HUD.

Use the current [upgrade and recovery instructions](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-INSTALL-KIT-README.md), [permanent-upgrade procedure](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/PERSISTENT-UPGRADES-2026-12-08.md) and [compatibility requirements](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/COMPATIBILITY.md). Historical package tools that automatically arm a one-boot trial are not the normal upgrade procedure.

Keep `THIRD_PARTY_NOTICES.md` and `vendor/nbt/LICENSE.md` with redistributed components. Original project files have no additional blanket license grant. Prior V1 releases/tags and private rollback packages remain unchanged.
