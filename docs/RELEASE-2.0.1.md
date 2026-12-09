# Supra Performance HUD 2.0.1

**Withdrawn:** compiled2.0.x downloads are no longer published because boost/gear could remain unavailable without ENET. Use [2.1.0](RELEASE-2.1.md). This document is historical; private recovery and source tags remain.

**2.0.1 is the performance update to 2.0.** It packages the exact internal 2.3.1 worker installed and restart-verified on the reference car. Packaging does not rebuild it. Layouts, native menus, gear/boost handling and saved settings are unchanged.

[Release and compiled downloads](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.1)

## Changes

- Faster RPM updates: response-paced requests use a 10 ms minimum interval, with callbacks waking rendering when data arrives.
- Shift indication uses that faster RPM path and the existing user-selected threshold and flash behavior.
- Timing logs use one clock reading so recorded selection time and duration agree exactly.
- Worker-only upgrade from exact public 2.0/internal 2.3. Preserve the installed supervisor, menus, preferences and permanent startup; retain exact 2.0 rollback.

All three layouts, six colors and the Media/Radio settings remain included. No receiver firmware change or full-area V3 feature is included.

## Measured result

The installed build's 15.174-second idle journal window recorded **14 ms p95 RPM receipt gaps**, compared with **101 ms** in the earlier released-build comparison. Local receipt-to-selection-acknowledgment was **15 ms p95, 26 ms maximum**, with **zero above 50 ms across 550 selections**. The strict timestamp analyzer passed. The samples are from separate bounded runs; this is not a claim of engine-to-windshield latency, ECU source age, physical scanout or universal spike-free behavior.

The new binary passed target loader and boost-log formatting self-checks, exact installation checks, one normal owner-operated restart, advancing RPM/heartbeat and byte-exact preference/permanent-startup checks. The owner confirmed the HUD updating and both displays normal. [Installation and timing report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.1/docs/V2-0-1-INSTALLED-2026-12-08.md).

## Downloads

- **Supra-HUD-2.0.1-Runtime.zip**: eight application runtime components, the unchanged five-file production menu, release/install/upgrade guides, worker build provenance, manifest, checksums and license notices.
- **Supra-HUD-2.0.1-Upgrade-Tools.zip**: offline-by-default reference-target preparation and transaction tools, baseline identities and upgrade documentation. It contains no private installation kit or factory files.
- **SHA256SUMS.txt**: verifies both ZIPs. Each ZIP also contains a manifest and checksums for its members.

The reference is a 2026 GR Supra 3.0 Premium six-speed manual, NBTevo_T24081I / QNX 6.5 ARM32 little-endian. These are **not universal installers**. A matched private drawing profile, target runtime audit, original configuration and exact rollback are required. The public packages exclude factory firmware/libraries, vehicle profiles/configurations, raw recordings, credentials and SDK/license material. Existing internal filenames are intentionally retained.

Use [install instructions](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.1/docs/INSTALL-2.0.1.md) or the [worker-only 2.0 → 2.0.1 upgrade](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.1/docs/UPGRADE-2.0.1.md). Already installed internal 2.3.1 needs no reinstall. The original [2.0 release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.0) remains unchanged for recovery. Extended road endurance, every warning and every boost-fault case remain separate qualifications.

Preserve `THIRD_PARTY_NOTICES.md` and `vendor/nbt/LICENSE.md` with redistributed components. Original project files have no additional blanket license grant.
