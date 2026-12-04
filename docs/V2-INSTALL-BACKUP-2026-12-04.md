# Refreshed V2 installation preparation — recovery receipt

Engineering commit `7366cd2b2275f1c944b42e956eb46bc29797765b` is pushed to `origin/v2-ux`; remote readback matched. Base checkpoint: `3870c6488791e8b47599cf939e38b7a24de7dd0c`. See [candidate, exact hashes and remaining acceptance](V2-INSTALL-READY-2026-12-04.md).

| Private Drive archive | Bytes | SHA256 |
|---|---:|---|
| [Portable V2 install kit](https://drive.google.com/file/d/14ab7bwmnx7i7AJBCHxB4TtBtIMvwmrkH/view) | 561,618 | `1576ec45de337a1bb0f4fd1661eda41621db1ffdd112325e7d68a75432373e24` |
| [Engineering evidence and recovery](https://drive.google.com/file/d/16NBXDaKtc4ynlxa4ZVDF2jv0-SKqDmjD/view) | 5,449,188 | `b15b64ff78f165a56ad553b9b3f9da04154d8c7d8082ac5725d2c60c66caab40` |

Drive metadata readback matches both sizes, SHA256 and MD5 (`3095af7edb32fd9a62c68fc8474c88cf`, `402162523ab5a0b39bb9c9bc6c405751`), expected parent and owner-only returned permissions. No sharing change was made. Every archive member was verified locally before upload. The portable ZIP contains the 25 checksum-listed kit files plus `SHA256SUMS`; its copied controller ran the offline plan independently of the checkout. Altered replacement and repaired-V1 bytes were separately rejected.

The private evidence archive retains **1,057 mapped files / 684 unique payloads**, each length/SHA256 verified: exact target binaries and all15 V1 baseline/recovery files, source/build identities, commands/logs/static audits, fresh host lifecycle/shift/upgrade validation, full receiver008 screenshots and transaction evidence, unchanged-image hashes, source archive and incremental Git bundle. All56 staged production build inputs match current repository bytes. The source archive contains the full tracked engineering tree; the bundle requires the base above.

Original receiver images, emulator executable/runtime and older regression evidence remain in prior verified recovery chains, explicitly identified in `MANIFEST.json`. Redundant emulator/portable-check copies and the licensed SDK image are excluded. No credentials or license keys are added. Earlier kits are preserved unchanged.

The portable ZIP extracts to `release/`; use its README and verify its checksums. For engineering recovery, verify `MANIFEST.json` against `payload/<sha256>` and restore into a new private workspace, preserving recorded modes. Do not restore directly to vehicle paths or put private profile/rollback bytes into Git. Local archives and verification records: `outputs/v2-install-backup-2026-12-04/`.

No car connection, installation, service restart, startup/configuration change or firmware write occurred. QNX compilation/static compatibility, host process tests, native receiver rendering and future vehicle acceptance remain separate claims. V3 licensing/activation is paused; V4 work is unchanged.
