# Receiver boot/admission — verified recovery

Engineering commit `b0b9abd28ee1ce3062ef09e9fa5f0c81e3d2bbb5` is pushed to `origin/v2-ux`; remote readback matches. Required incremental Git base: `4f8016361ba23cb9bee2466dd5b8b0e8839e1939`. See the [measured result and activation limitation](V3-BOOT-ADMISSION-2026-12-04.md).

[Private Drive archive](https://drive.google.com/file/d/1XEg9VKyQmalvcmPOgVBZvd7ExKPKc1sw/view?usp=drivesdk): **5,057,699 bytes**.

- SHA256: `62938d6439d176ed7d3a881b6c0297f37926b1d909ceca02e7b4a4201f32d106`.
- Drive readback MD5: `3df7e40592e104d6f46c8117895b5c47`, matching locally.
- All138 mapped files /88 unique payloads verified by size and SHA256.
- Drive size, parent and owner-only returned permissions verified.

Includes all six newly selected raw BTLD/FLSL package members, original archive listing, all decoded segments and eight recovered GP bootloader sections, native boot-manager and receiving-handler results, preliminary mapping/decoder outputs, original static evidence, exact successful tool-source snapshots, seven additional decoder/preservation controls, source archive and verified incremental Git bundle. No selected new evidence files were excluded. The giant archive is not required to reproduce the native tests.

Original Supra008 application/flash-layout inputs remain dependencies in the [existing verified recovery chain](V3-NONFLASH-ACTIVATION-BACKUP-2026-12-04.md), including [dashboard follow-up recovery](HUD-DASHBOARD-CONTENTION-BACKUP-2026-12-04.md). Every reused5FFC file hash is recorded in `native-b/report.json`. No SDK, license or credentials included.

Restore only into a new private workspace after verifying each mapped path, size and payload hash. This archive is research evidence, not a RAM loader, vehicle installer or bootable deployment package. Local verification and Drive readback are retained under `outputs/v3-receiver-boot-admission-backup-2026-12-04/`.
