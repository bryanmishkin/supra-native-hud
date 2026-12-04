# Verified rtserv2 host evidence recovery

Engineering commit: `0f5c43b10495090d86605878dc542cae659998d4`, pushed to `v2-ux`.

[Private owner Drive archive](https://drive.google.com/file/d/1qOIbiuBhvtikqPw9zOdCwaDEbYljZHjt/view?usp=drivesdk)

- File: `supra-v3-rtserv2-host-evidence-2026-12-04.zip`
- Size:22,005,214 bytes.
- SHA-256:`210037249495f0f205aa6d8264d7bd8d57453b105f7310f00de48f1835298994`
- MD5:`070cfd77b5e58cc798e5257b07a155ca`
-127 mapped files /123 unique hash-addressed payloads; every payload independently read back from the local archive and checked against size/SHA-256.
- Drive metadata readback matches size, SHA-256, MD5 and the existing destination parent. Returned permissions contain only the owner's user entry; sharing was not changed.
- Incremental Git bundle verified against `ae6255e0876cfc76c35d28ccc31ba5ed99b8aad7`; exact engineering-source archive included.

The private archive retains the owner-supplied ZIP and tools, remote identity metadata, matching release documentation, isolated-host build log/configuration/package versions, actual help/connection logs, setup failures, source snapshots and independent audits. Proprietary bytes are private recovery data and are excluded from Git. No license keys or credentials were added.

The separately named local Wine runtime image is retained; its Docker image bytes are not duplicated into this archive. Base/image identities, package list and build recipe are preserved. The prior [emulator recovery](V3-MULTI-CLIENT-BACKUP-2026-12-04.md) and its original-input dependencies remain required for later target testing. This turn did not execute a target handshake or loader.

Restore into a fresh private workspace, verify every manifest-mapped payload and preserve recorded file modes. Do not restore to vehicle paths or place vendor binaries/firmware in Git. The actual host result and remaining prerequisite are in the [execution report](V3-RTSERV2-HOST-2026-12-04.md).
