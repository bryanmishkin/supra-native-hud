# Converter owner closure recovery receipt

Engineering commit: `520156c05b1b27858f5fd7227c49ff70fc86a987`, pushed and verified on `origin/v2-ux`.

[Drive evidence archive](https://drive.google.com/file/d/1Hv_dIW2sciSPE7R5mBm0MLjPTfbhDjD3/view?usp=drivesdk) contains all 18 mapped files needed for the read-only owner audit: exact application and initialized RAM, four reused admission/registry reports, new caller/ownership and preservation reports, audit sources, current documentation and an incremental Git bundle.

- Size: **9,565,881 bytes**.
- SHA-256: `8210c50f51879f0868b8ea57f7b5b11a722bcc46263feb9a582bb3cedc103a54`.
- MD5: `d5ec4920530c56e9c8c766675129cffd`.
- Every archive member's size/SHA-256 was verified locally; Drive metadata readback matches the archive size and MD5.

Extract into a new directory only. Follow `README.txt` and verify `MANIFEST.json`. The included incremental Git bundle requires parent checkpoint `846c178e8baec07e4a01c78f281f352c0ae2a112`; it was verified against the local repository. The [previous complete recovery checkpoint](V3-OABR-BACKUP-2026-12-03.md) retains the broader original firmware/runtime files and earlier experiments. This new archive includes the two original inputs needed to reproduce this bounded audit, not another copy of every historical experiment.

Private local archive and checksums: `outputs/v3-converter-owner-backup-2026-12-03/`. Original firmware/profile bytes remain outside Git. The [decision report](V3-CONVERTER-OWNER-CLOSURE-2026-12-03.md) closes this converter route without claiming universal impossibility; no vehicle or installed V1/V2 changes occurred.
