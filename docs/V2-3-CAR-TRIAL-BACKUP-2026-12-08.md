# Verified V2.3 trial recovery — 8 December 2026

Report commit `91e795b1a08666331b406ab5668b2f78d950da23` was pushed and independently matched against remote `v2-ux`.

The [private session recovery archive](https://drive.google.com/file/d/19fueMuQ8uiZD2usY8kRMU0PCrfAtaM-F/view) preserves original pre-upgrade logs, complete command/byte evidence, failed controls, owner observations, exact V2.3 release and V2.2 binary/menu rollback, target logger/runtime checks, the refused permanent-save attempt and confirmed disconnection. It includes tracked source at that commit and an incremental Git bundle based on `8f766d0bd63836504fe215f29e29f05cccfa526b`.

- File: `Supra-V23-Car-Trial-2026-12-08-private.zip`
- Size: 23,692,147 bytes.
- SHA-256: `2c22206ea788d46ec3e623ab2664dab0137e15646a7d0958d9ca55582cf58bd9`.
- MD5: `2fc6ccfe34491a6ba47926bec5aa2bf5`.
- 1,449 logical files / 286 unique payloads.
- Local ZIP CRC and all mapped lengths/hashes passed. Drive metadata matches size/MD5 and reports only owner permission. A complete downloaded readback independently matches SHA-256/MD5, ZIP CRC and every mapped payload.

Local receipts: `outputs/v23-car-trial-backup-20261208/`. Restore into a new private directory and verify the manifest; do not automatically execute a recovered helper or deploy. Prepared `commit-shortened.py` and `final-car-check.py` are retained as source but were **not executed**. This receipt was written after the immutable archive and is not inside it.

**The archive does not turn the trial into a permanent install.** The car session ended at the owner's request with V2.3 running for the current boot and no persistent enable token written. See the [precise installed state and acceptance gap](V2-3-CAR-TRIAL-2026-12-08.md). No later car access occurred. The previous [full emulator/build recovery](V2-3-BACKUP-2026-12-08.md) remains separate and unchanged.
