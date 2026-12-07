# Native menu controls and placement — verified recovery

Engineering commit `84428df81ab7ec6b9956f833d565883defafaf45` is pushed to `origin/v2-ux`; remote readback matches. Its base is `d5c96deed6e800fc883d5191ee9a5cc8ff7ebd3d`. The pre-existing untracked browser-rehearsal directory remains untouched.

[Private recovery delta](https://drive.google.com/file/d/1ZYLy2R_EojPFqO_Z6BgRf8wT1a1_llgK/view?usp=drivesdk): `Supra-V22-Native-Menus-2026-12-07-delta.zip`, 23,631,080 bytes, SHA-256 `e23e6308236c3dedc0633c7138c41b0e9eb9f445e449ea2bcef08a45f36606b0`.

This delta **requires the earlier base archive**, identified by the [verified base recovery report](V2-2-NATIVE-HMI-BACKUP-2026-12-07.md) and [private base index](https://drive.google.com/file/d/1XXVM4KDMM67fa_tNgG7FRBKViVWKG_4W/view). The base archive SHA-256 is `8945c16feb2a59e8d75144970df443305de4c08ced7eef231ce163b1c76f2c3d`. Restore only into a new private offline directory after verifying both archives and every mapped payload. Do not execute or deploy restored contents automatically.

The delta contains608 new payloads and references7,690 base payloads, covering12,483 file mappings and four symlink descriptions. It includes source/archive and incremental Git bundle, exact inputs and modified emulator components, shader/native-code analyses, target rehearsal build and audit, original native action/persistence and placement-failure runs, ordered controller records, unedited screenshots, the unqualified factory-HUD review package and original failed controls. Final I/J/K temporary helper binaries are retained by exact identity. Earlier launcher-deleted temporary helpers are not claimed recovered.

A fresh Drive download matched the original size and SHA-256. ZIP CRC, all8,298 distinct base/delta payload hashes and all mapped lengths passed. Drive metadata matches the expected parent, size and MD5 `96898ef45af9ef05cee5345aac69d9a6`; permissions remain owner-only. No sharing change was made. Local receipts are under `outputs/v22-native-menus-backup-20261207/`.

Excluded: licensed SDK/image/license material, host system/Codex graphics libraries, giant firmware archives, duplicate packed root images and shared guest RAM. Reproduction needs the retained licensed dependencies and relocated private paths. This is not a standalone emulator appliance. This later receipt commit is not retroactively part of the archive.

[Results and limitations](V2-2-NATIVE-MENU-CONTROLS-2026-12-07.md): actual native actions and saved-value reload passed at the historical Media/Radio entry. The V2.2 candidate now targets factory HUD state583, but native entry fails at the unavailable Displays582 parent. The post-restart RPM screenshot is blank despite its native model showing6700; visible post-restart RPM remains unverified. These failures are preserved. **The menu is not cleared for installation.** Installed repaired V2.1, original inputs, V4 and the physical car remain unchanged.
