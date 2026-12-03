# OABR bitmap and destination investigation backup

Engineering commit: `53bf09755bd368df402982fa6b9c8fa7cd4d6425`, pushed and independently verified on `origin/v2-ux`.

[Drive recovery control](https://drive.google.com/file/d/1d2GopzHmDqqkGhYB6ied76YXteBNXWSY/view) contains the reports, native Mid HUD screenshots, part links, checksums and restore tool. Its 77,778 bytes and MD5 `15b531c6c02e03d1370ad424fa0ebb4f` match the local control archive.

The evidence archive maps 1,414 files to 844 unique payloads, retaining 7,668,127,470 bytes of logical evidence in a 196,481,407-byte deduplicated ZIP. This includes all eleven paired OABR trials, request bytes, frame identities, native observations, GPU commands/replays, isolated runtime copies, source helpers, the Git source bundle, destination callback/provider experiments, exact firmware inputs and the High/RR comparison.

Archive SHA-256: `6747e1585bd4103a5f144d89944fcf23939ce4fcb47aa1c45b5537bde0343761`.

| Part | Bytes | Drive |
| --- | ---: | --- |
| `evidence.zip.001` | 73,400,320 | [Part 1](https://drive.google.com/file/d/1f1-dKxtVkTjxO4sqW_59YajnM1iymZwa/view) |
| `evidence.zip.002` | 73,400,320 | [Part 2](https://drive.google.com/file/d/1rhk8gGdrMUoscZ9MYou2imMQMZXY_iDG/view) |
| `evidence.zip.003` | 49,680,767 | [Part 3](https://drive.google.com/file/d/1GzksC0lCBaO_aX3QR2Zp54qaZ9oYjKjP/view) |

Every uploaded part's reported size and MD5 match its local bytes. The local recovery tool verified all part SHA-256 values, the joined ZIP and all 844 unique payloads. It also checked all 1,414 recovery paths. Restore writes only into a new directory and leaves originals untouched.

Private local backup: `outputs/v3-oabr-backup-2026-12-03/`. The previously verified full BMW retention backup remains separate; this checkpoint does not replace it or delete further inputs.

Acceptance remains scoped: Mid external bitmap updates succeeded; Mid HUD selection used disclosed diagnostic configuration; Supra rejected the new resource type. No stock external 408×132 Supra binding or vehicle installation is established. Original firmware, installed V1/V2 and disconnected vehicle state were preserved.
