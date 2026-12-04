# Independent early-capture recovery receipt

Engineering `37c987f838b073e45489b77de135540ca3a93210` is pushed to `origin/v2-ux`; remote readback matched. Base checkpoint: `98f2d1bfaffbeb44ab0d0cbecccb0b5ab82c830a`. [Implementation, native evidence, configuration and remaining prerequisites](V3-EARLY-CAPTURE-2026-12-03.md).

[Verified private evidence archive on Drive](https://drive.google.com/file/d/1I_03Tiyjoi_7Bs7-tnvCQxLLeAGTvONq/view?usp=drivesdk)

- Size: **2,400,684 bytes**.
- SHA-256: `80f0b4ab2f9b9887b075a38ed7c588919d4fcd4604a2cbe3e8c56324c9087e8e`.
- MD5: `e7bb1972599a5ca7b8f5db35016041fd`.
- **129 mapped files / 114 unique payloads**. Every mapped length and SHA-256 verified; Drive metadata readback matches local size and MD5.

Includes both actual QNX executables and matching source copies, static ABI/import audits, compiler/build records, host process and fault-test artifacts, accepted 28-test log, native starter execution reports, focused disassembly, exact retained starter/expanded boot image/manifest and recovered plugin, original V1-preserving startup bytes, exact **unapplied** candidate/diff/inventory, byte-exact restoration check, source/docs and a verified incremental Git bundle requiring the base checkpoint. The prior recovery receipt and libpcap notice are included. SDK installation/license material and the copied SDK header are excluded; no giant firmware archive is included.

Extract into a **new** directory. `MANIFEST.json` maps workspace-relative paths to deduplicated `payload/<sha256>` members. Verify all lengths/hashes before restoration in a separate workspace, following `README.txt`. Never restore these files into installed vehicle paths. Firmware, original inputs, binaries and private configuration remain outside Git.

The implementation and review draft are retained, but installation remains blocked on QNX readiness publication/removal and whole-boot supervision qualification. Native fixture boundaries and host-versus-target execution distinctions remain as documented. No QNX runtime execution, live capture, startup change, deployment, service restart or vehicle operation occurred. No drawing provider, receiver acceptance or full 408×132 output was established. V1/V2, V4 and the car remain unchanged.

Local verification: `outputs/v3-early-capture-backup-2026-12-03/`. Private engineering evidence: `outputs/v3-early-capture-2026-12-03/`.
