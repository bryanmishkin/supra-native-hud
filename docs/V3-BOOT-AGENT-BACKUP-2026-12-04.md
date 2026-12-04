# Verified bootloader-agent evidence recovery — 4 December

Engineering commit: `e9b238e9a1443bfe7ae28594cda2c8f12305b6a2`, pushed to `v2-ux`.
Git bundle base: `2568c4c9f9f621e8c5f1340282e15844e81dbe43`.

[Private Drive evidence archive](https://drive.google.com/file/d/1VJToC0I_zuBa8dVfvhuqMVRk3kt_NIlz/view?usp=drivesdk)

- Size:8,587,464 bytes.
- SHA256:`c964f3efd8d8c4aa670afafa3b12ba2c9f9590d8d2a16484c71e984d158b5ca3`.
- MD5:`3dd1057ef62d2334a962d5c9ceed2ff4`.
- 231 mapped files,143 unique payloads; every payload hash and length verified locally.
- Drive metadata matches the exact size and MD5; only the owner permission was returned. No sharing permissions changed.

The archive contains the Git bundle/source archive, native controls, failed and successful boot observations, exact source versions for final observations, PCAPs, logs, manifests and all eight original GP boot sections used. It also includes the exact existing macOS x86_64 QEMU executable, its dynamic-library requirements, relevant board-model source and the observer helper. It is not a portable emulator distribution or a vehicle deployment kit. No SDK/license material or credentials were included.

Restore content by the archive's hash-addressed manifest into a new private workspace, preserving executable modes. Verify every size/hash before use. Original package provenance remains in the [preceding verified recovery](V3-BOOT-ADMISSION-BACKUP-2026-12-04.md); reacquiring the giant firmware archive is unnecessary for these tests. Keep firmware, generated images and captured native objects outside Git.

[Engineering result](V3-BOOT-AGENT-2026-12-04.md): the modeled hardware-ID correction permits native boot-agent driver and TCP/IP initialization. External executable admission, V3 activation and physical-board identity remain unproved. Saving this evidence does not close those boundaries.
