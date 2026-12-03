# Native MOST investigation recovery receipt

Engineering commit: `2e4f4aeeaa1d138c6a89a89cf6dabb955a18e573`, pushed and verified on `origin/v2-ux`.

[Drive evidence archive](https://drive.google.com/file/d/1hQ_hF_vLEq5dkMgsfpxwfXVNlNAc0-ka/view?usp=drivesdk) contains **55 mapped files / 55 unique payloads**: exact captured controller and five libraries, captured MOST service, native reports and serialized bytes, disassembly, runnable scripts, pinned upstream sources, prior registry evidence, current report and an incremental Git bundle.

- Size: **7,468,935 bytes**.
- SHA-256: `326ddbf5c3daf416bd5312515d72d47228e69485a7573494b811cfeb37232af7`.
- MD5: `7af2793e75d8526098696fdd5d051d10`.
- Every archived payload's SHA-256 and mapped size was verified. Drive metadata readback matches the archive size and MD5.

Extract into a new directory. `MANIFEST.json` maps workspace-relative destinations to deduplicated payloads; follow `README.txt`. The verified incremental bundle requires `75974422651cdc4b930ff1797ae224a88ea65408`, the [prior recovery checkpoint](V3-RAM-LOADER-BACKUP-2026-12-03.md). The analysis environment requires Unicorn, Capstone and pyelftools. This is not a standalone booted emulator distribution.

Private local archive, manifest, builder, checksums and Drive receipt: `outputs/v3-most-backup-2026-12-03/`. Factory bytes remain outside Git. Original receiver inputs, installed V1/V2 and the physical car are unchanged.

[Result and boundaries](V3-MOST-NATIVE-2026-12-03.md): native sender and connection gates execute, including factory type4 configuration. Actual Supra binding, downstream wire framing and full408×132 rendering remain unproved. No car deployment is qualified by this archive.
