# QNX SocketIPC recorder recovery receipt

Engineering `a064e3846fd0d8396b6b2c45cd34b21f5762a709` is pushed to `origin/v2-ux`; remote readback matched. Base checkpoint `c4892cd5ed4a47ec704fb0c86986274ba4b2c894`. [Build, ABI/import audit and boundaries](V3-SOCKETIPC-QNX-BUILD-2026-12-03.md).

[Verified private recorder/evidence archive on Drive](https://drive.google.com/file/d/1gfyziyB3BiPLPwCYb0VpEaQ6rvne5xwl/view?usp=drivesdk)

- Size: **671,064 bytes**.
- SHA-256: `ab502e9ec3ce4a5944f29067c4f6e3098fd110dbbb505d2e8b4335e424980465`.
- MD5: `552deedcd4d8d6d00c66ade08f34bfba`.
- **69 mapped files / 67 unique payloads**, all mapped lengths and SHA-256 values verified. Drive metadata readback matches local size and MD5.

Includes the actual150,743-byte QNX target recorder (SHA-256 `d92e2fbc83c3d16293056f5dc036527c0f0e4def765f87a21c97816ec64819c3`), exact C source copy, three build-attempt logs, compiler/linker and SDK readelf metadata, retained runtime libraries/prior recorder comparison inputs, host tests, versioned-import/ABI audits, cleanup records, source/docs and a verified incremental Git bundle requiring the base checkpoint. The libpcap notice is included. No SDK installation/license material or giant firmware archive is included.

Extract into a **new** directory. `MANIFEST.json` maps workspace-relative paths to deduplicated `payload/<sha256>` members; verify sizes/hashes before restoration. Follow `README.txt`. Do not restore to installed vehicle paths. This archive complements the [previous capture-feasibility recovery](V3-SOCKETIPC-FEASIBILITY-BACKUP-2026-12-03.md).

Compilation/static audits passed;13 host recorder/decoder groups and four audit controls pass. No QNX runtime execution, live interface capture, vehicle write, startup change or deployment occurred. The separate startup-ordering prerequisite remains unresolved. No drawing provider, receiver acceptance or full408×132 graphics capability follows from this build.

Local artifacts and verification: `outputs/v3-socketipc-qnx-backup-2026-12-03/`. Build evidence: `outputs/v3-socketipc-qnx-build-2026-12-03/`. V1/V2, V4 and the car remain unchanged.
