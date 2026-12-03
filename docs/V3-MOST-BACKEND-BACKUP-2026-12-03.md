# MOST backend investigation recovery receipt

Engineering commit: `02a096821fbdf7f0d6214863dabb2e40d9183ba7`, pushed and verified on `origin/v2-ux`.

The recovery ZIP contains **372 mapped files / 340 unique payloads**: exact-version Toyota BTLD bin/XML and extracted Jacinto code/configuration, retained BMW comparison inputs, captured OMAP code/libraries, native reports, packet bytes, disassembly, runnable scripts, prior registry evidence, environment inventory and an incremental Git bundle.

The upload service limits files to 100 MiB, so the verified ZIP is stored as two ordered parts:

| Drive file | Bytes | MD5 verified by metadata readback |
| --- | --- | --- |
| [Part 01](https://drive.google.com/file/d/14foqcEUsCgE-gRt3s3TYwVaJ4rxeX9O7/view?usp=drivesdk) | 83,886,080 | `a10ec55557df6d96878fe6c1ba176f5a` |
| [Part 02](https://drive.google.com/file/d/1xPZexP_FOrpV4-frCfbDo7x5jZc_2L-W/view?usp=drivesdk) | 78,108,970 | `bde8d6746a124c8f5fe20ba21f594f6d` |
| [Part manifest and assembly instructions](https://drive.google.com/file/d/1wWDc7L-Nm6hRLapa0pO5a8m_RwJo2rbp/view?usp=drivesdk) | 818 | `17657ac21b6774706c2821b8a1123fa8` |

Concatenate part01 followed by part02 into `supra-v3-most-backend-evidence.zip`. Verify before extraction:

- Size: **161,995,050 bytes**.
- SHA-256: `6a8960c6e09baa54c0564bf0bd21fb5ec2850eac9484d3d2049339c9cc9c1352`.
- MD5: `d05a422e06d5d0ea4b4e744c7479c3b4`.

Every internal payload hash and mapped length was checked; concatenated part hashes reproduce the full archive hash. All three Drive sizes and MD5 checksums match local files. The initial single-file upload was rejected before upload by its size limit; the two parts above are the successful recovery copy.

Extract to a new directory. `MANIFEST.json` maps workspace-relative destinations to deduplicated payloads; follow `README.txt`. The verified incremental Git bundle requires checkpoint `861885790b0eff6355a3c9f3fa69cfffcd8150c4`, whose evidence is recorded in [the prior recovery receipt](V3-MOST-BACKUP-2026-12-03.md). Original receiver/emulator inputs remain in earlier checkpoints; this is not a standalone booted emulator distribution. The full Toyota archive was not duplicated into this backup; the exact selected boot bin/XML, extracted components and archive-verification manifest are included.

Local recovery files, builder, part manifest, checksums and Drive readback: `outputs/v3-most-backend-backup-2026-12-03/`. Proprietary files remain outside Git.

[Result and limits](V3-MOST-BACKEND-2026-12-03.md): real backend identity, pending connection, SocketIPC packet construction and registry source are established in bounded native execution. Actual Supra HUD drawing-provider binding, receiver acceptance and full408×132 custom rendering remain unproved. No car installation is qualified. Original receiver inputs, installed V1/V2 and the disconnected vehicle remain unchanged.
