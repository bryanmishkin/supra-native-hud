# SocketIPC capture-feasibility recovery receipt

Engineering `57d737225f894ba2babbb587de0aa7866237b7ef` is pushed to `origin/v2-ux`; remote branch readback matched before this receipt. Base checkpoint: `30ebd3413a38fc4059a73ab81df213f1b6f8fde0`. [Decision and exact boundaries](V3-SOCKETIPC-FEASIBILITY-2026-12-03.md).

[Verified private evidence archive on Drive](https://drive.google.com/file/d/1AB2vqHoT_HXFftTZkWUXwrGcIyPe2nWk/view?usp=drivesdk)

- Size: **528,260 bytes**.
- SHA-256: `f85735c8058bbd6c2ea89c7f270848f13819cf6994e46b4216dcdd08bdbd5396`.
- MD5: `7f437ba796ec9f1a701c1de4b5d4ba11`.
- **99 mapped files / 87 unique payloads**; every mapped length and SHA-256 verified locally. Drive metadata readback matches size and MD5.

Includes local build-engine diagnostics, new host recorder binary/hashes, failed and passing validation logs, exact retained OMAP executable, original startup/configuration/socket/route evidence, annotated native retry analysis, preservation checks, tools/docs and a verified incremental Git bundle requiring the base checkpoint. SDK image/build-history metadata is included; licensed SDK binaries/license material and giant archives are not. The previously verified [RX recovery archive](V3-MOST-RX-BACKUP-2026-12-03.md) retains the packet corpus and prior native evidence.

Extract into a **new** directory. `MANIFEST.json` maps workspace-relative paths to `payload/<sha256>` members; verify each length/hash before restoration into a separate workspace. Follow `README.txt`. Do not restore over installed applications. This incremental archive is not a complete SDK or booted emulator.

The host binary is Mach-O arm64. **No new QNX target executable was built** because the local Docker engine was unavailable before compilation.13 offline recorder/decoder groups pass. The static audit establishes conditional retry code, not an observed natural reconnect window. No supported independent pre-connection recorder ordering or midstream boundary witness was recovered; complete-startup capture is not ready under unchanged setup. The startup-wrapper design is separate-review-only and was not built/applied. No original provider registration, compatible Supra drawing adapter, receiver acceptance or new408×132 output is claimed.

Local recovery files: `outputs/v3-socketipc-feasibility-backup-2026-12-03/`. Private analysis: `outputs/v3-socketipc-feasibility-2026-12-03/`. Eleven referenced evidence/source files rehashed unchanged. Installed V1/V2, separate V4 work, original inputs and the physical vehicle were unchanged.
