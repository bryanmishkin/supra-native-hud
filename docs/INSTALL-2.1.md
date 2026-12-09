# Install Supra Performance HUD 2.1.0

Public 2.1.0 packages the exact reference-installed internal 2.4.1 worker and native2.1 menu. [Release notes and downloads](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.0). Existing installations should follow [the baseline-matched upgrade guide](UPGRADE-2.1.md), not fresh-install staging.

## Compatibility and requirements

Reference: 2026 GR Supra 3.0 Premium **six-speed manual**, NBTevo_T24081I, QNX 6.5 ARM32 little-endian. Other head units, ECUs and automatic transmissions require their own compatibility verification. The factory diagnostic source and manual-gear identity checks are intentional; do not bypass them to make another vehicle appear supported.

Installation requires an ENET cable, suitable laptop, Python 3, and already authorized host-verified SSH access. The project does not unlock access. A licensed QNX SDK is needed only for rebuilding, not to use the compiled files. The reference owner confirmed subsequent cold start without ENET; normal operation does not need an attached laptop.

## Verify the downloads

Download both release ZIPs and `SHA256SUMS.txt` to a new directory:

```sh
shasum -a 256 -c SHA256SUMS.txt
unzip -l Supra-HUD-2.1.0-Runtime.zip
unzip Supra-HUD-2.1.0-Runtime.zip
unzip Supra-HUD-2.1.0-Upgrade-Tools.zip
```

The Runtime ZIP contains eight application components, five menu files, provenance and member checksums. GitHub's generated source archive is not the compiled package. Preserve the internal `v1` installation path, binary names and `SupraV22Settings` plugin identity.

## Fresh installations need a private matched kit

There is no universal one-command fresh installer. Before installation, verify original startup configurations, target HMI/navigation identities, ARM dependency/import compatibility, the vehicle's tested drawing profile, menu permissions, free space and exact rollback. Factory firmware/libraries, profiles, startup files, credentials and SDK material are excluded from the public download.

The [foundational installer](../PERSISTENT-INSTALL.md) describes the historical V1 startup-gate contract. A fresh 2.1 deployment needs a reviewed target-specific kit combining that base installation with the production menu and worker. The public Runtime ZIP alone is not that kit. Do not change hash checks or replace a profile with another vehicle's data.

During a separately authorized parked session, preserve logs first; apply only the reviewed transaction, verify exact bytes and cleanup, restore read-only protection, and establish permanent startup through a normal restart. A file copy or successful compile is not acceptance. Firmware replacement is not part of this release.

## Controls and ongoing checks

Open **Media/Radio → Performance HUD**. Choose the five numeric readings under **Data fields**, one of three layouts, base/warning colors, dashboard on/off, and shift-light enable/steady/flash/RPM. Settings survive restart. The tach remains tied to RPM even if you select another numeric reading.

The owner has confirmed cable-free cold-start operation on the reference car. Added metrics have valid original car responses and corrected offline tests; final per-field moving validation and longer road testing remain pending. If values disappear, preserve logs before restart. See [operations](OPERATIONS.md) and [current acceptance](FACTORY-METRICS-INSTALLED-2026-12-09.md).
