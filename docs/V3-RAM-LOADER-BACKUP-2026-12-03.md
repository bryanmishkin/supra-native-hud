# RAM-loader investigation recovery receipt

Engineering commit: `e3823dddee560918079c3367aeb6d501eb7857f2`, pushed and verified on `origin/v2-ux`.

[Drive evidence archive](https://drive.google.com/file/d/1TeYZ_Zh1IE-BizXnOkN32ffv3nNSkuyH/view?usp=drivesdk) contains all new experiment files, including isolated paired images, boot/output logs, runtime reads, baseline/final screenshots, exact sixteen decoded components, sources, reports and an incremental Git bundle. There are **96 mapped files / 73 unique payloads**.

- Size: **58,130,381 bytes**.
- SHA-256: `be1c7d7a9a4f1c6e5e7af803f08a258f956bcfd674044f65b1552a74a2826dd9`.
- MD5: `fd027549b81e188dadc7a92548bcb903`.
- Every unique payload's SHA-256 and every mapped size were verified after archiving. Drive metadata readback matches the archive size and MD5.

Extract only into a new directory. `MANIFEST.json` maps deduplicated payloads to workspace-relative destinations; follow `README.txt` before restoring. The verified incremental bundle requires `e1237ad9f8319818d36d097a6919844ca4981232`, the [previous closure receipt checkpoint](V3-CONVERTER-OWNER-BACKUP-2026-12-03.md). Established QEMU/emulator tooling is covered by earlier [recovery checkpoints](V3-OABR-BACKUP-2026-12-03.md); this archive is not a standalone emulator distribution.

Private local archive, manifest, builder, checksums and Drive receipt: `outputs/v3-ram-loader-backup-2026-12-03/`. Original firmware and private runtime inputs remain outside Git.

[Assessment and limits](V3-RAM-LOADER-ASSESSMENT-2026-12-03.md): the new ELF experiment emits core-dump headers, and initialized reads confirm empty loader/download sections. General name lookup is initialized; no supported loader server or external program admission is demonstrated. Exact display cleanup and protected input hashes pass. Installed V1/V2 and the car remain unchanged.
