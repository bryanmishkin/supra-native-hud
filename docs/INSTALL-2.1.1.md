# Install2.1.1

Download `Supra-HUD-2.1.1-Runtime.zip` and `SHA256SUMS.txt` from the release and run `shasum -a 256 -c SHA256SUMS.txt` before extraction. The ZIP contains eight application components, five production menu files, component provenance and member checksums. It contains no factory firmware, vehicle profile, SDK, credentials or recordings.

Reference compatibility remains2026 GR Supra3.0 Premium6MT, NBTevo_T24081I, QNX6.5 ARM32. Fresh installation still requires an individually matched private kit: original startup files, verified drawing profile, retained target-library audit, menu permissions, free space, authorized access and exact rollback. A compiled runtime alone does not establish those prerequisites. Keep internal installation paths and the existing `SupraV22Settings` identity unchanged.

The foundational source-tag installation documentation explains the startup gate; it must be adapted in a reviewed private kit using the2.1.1 supervisor/handoff identities. Do not execute the historical2.1.0 worker-only upgrade for this two-file repair. Existing installations should use [the2.1.1 upgrade requirements](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.1/docs/UPGRADE-2.1.1.md).

Menus remain **Media/Radio → Performance HUD**, with three layouts, selectable fields and colors, dashboard toggle, and shift-light controls. Settings and permanent activation must survive the normal restart check. Cable-free operation is confirmed on the reference car. Two completed drives are owner-reported; intermittent flicker and diagnostic gaps remain. Preserve logs before restarting after a fault.
