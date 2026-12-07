# Verified native RPM-slider recovery — 7 December 2026

Engineering commit `8bc8ddd25cc29958527459ab1008d9c5ff6798b0` is pushed to `origin/v2-ux`; remote readback matches. It includes the owner-provided placement research `b5b123499a74c7b0b41d1387ec00c6678509303b`. The separate research checkout and pre-existing untracked browser-rehearsal directory are preserved.

[Private slider evidence delta](https://drive.google.com/file/d/1NDxqVlcjzva1GAnTN5EdKdxqWgqoR7Uu/view) contains the final F source/build/package, native screenshots, ordered controller input, frozen logs, verifier, original failed trials and rejected preview/cancel implementation. It also contains a source archive and an incremental Git bundle from0543d27 through the engineering commit.

The delta is8,396,274 bytes, SHA-256 `a41e4274770d9dee32060fcbbcd7d69d6ab1cfbf3f3fd4c8e755eacaa78d0d6d`. Its manifest maps11,178 files and4 symlinks through content-addressed payloads. Recovery additionally requires the [native HMI base](V2-2-NATIVE-HMI-BACKUP-2026-12-07.md) and [native menu delta](V2-2-NATIVE-MENU-BACKUP-2026-12-07.md); this8MB delta is not standalone.

A fresh Drive download matched the original size and SHA-256. ZIP CRC and all7,610 distinct referenced payload hashes passed against the two verified base archives and the downloaded delta. Drive metadata matches the expected parent, size and MD5 `211db524d990b39215fee8d0ca3d5d0f`. Permissions remain owner-only; no sharing change was made. Private receipts are under `outputs/v22-native-slider-backup-20261207/`.

Excluded: licensed SDK/image/license material, host system/Codex graphics libraries, giant firmware archives, duplicate packed root images and shared guest RAM. Reproduction needs retained licensed dependencies and relocated private paths. The frozen manifest identifies generated boot inputs; failed temporary artifacts deleted by earlier launchers are not claimed to have been recovered. B/C/E/F available helper binaries are retained by identity. Restore only into a new private workspace; no automatic installation or execution is supplied.

This receipt commit is later than the archived engineering commit and is not retroactively included in that archive. Native menu acceptance is documented in the [slider report](V2-2-NATIVE-RPM-SLIDER-2026-12-07.md). Physical head-unit verification and whole-head-unit reboot persistence remain untested. InstalledV2.1, the car and separate V4 work are unchanged.
