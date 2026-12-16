# Verified lifecycle recovery archive — 16 December 2026

Engineering commit: `b56c0ada7a945258f974410799f60338506ac483`, branch
`fix/factory-lifecycle-20261216`. The remote branch was verified at that commit.
Subsequent receipt-only changes do not change the archived implementation.

This is offline lifecycle qualification, not an installation package or a proven
battery fix. Installed 2.4.6-frame-stability and the previously prepared
2.4.6-recovery-records upgrade/rollback remain unchanged.

| Artifact | Verified result |
| --- | --- |
| [Supra-Lifecycle-M34-20261216.zip](https://drive.google.com/file/d/1FvWjJK0NLDbXJWw-EJ2CLFc-sdNCLpDN/view) | 13,133,082 bytes; 926 manifested entries; source archive's 1,899 entries compared with their exact committed blobs |
| Archive SHA-256 | `374078815be06bd93acf7a5887f10dfa92e2071d3e9ef042417b06db423a2737` |
| Manifest SHA-256 | `501369aaba0cdb79a8645c82872d3a11a56131945e02d30d2bb73e8b9656901e` |
| [Cumulative artifact index M34](https://drive.google.com/file/d/1rjzcO-bFlvAJejGyMnJ8mITI6cKSnWLM/view) | 21,019,531 bytes; 34 archives; 34,901 members |
| Index SHA-256 | `0f8c912d20fca3752038f3ad1b8688bee5e59b7abbdc5ef47209ad22bb0fceb7` |

Both uploads were downloaded back. Archive size/hash, ZIP integrity, exact entry
set, manifest hash and every member's size/hash matched. The downloaded index's
size/hash and archive/member counts matched. Drive metadata reported each file
unshared with only the owner's user permission. Upload success alone was not used
as verification.

The archive retains source and patch, project-owned host binaries and QNX policy
self-check, build/audit receipts, native decision results with disclosed fixtures,
final process/timing results and the earlier failed/superseded controls. No OEM
binary/library, private profile, SDK/license file, credential or raw native
disassembly was included. Local originals remain preserved. Exact installed
rollback and the earlier stabilization kit remain in
[verified M33](https://drive.google.com/file/d/1jjMSZwcgwBjdxABVTPCWNAU2d5HgUI14/view),
with their own [receipt](RECOVERY-POWER-BACKUP-2026-12-16.md).

Local receipts are retained under `outputs/factory-lifecycle-20261216/`:
`archive-M34-verified-receipt.json` and `index-M34-verified-receipt.json`.
The new archive is not marked vehicle-ready in the cumulative index.

[Qualification and remaining boundaries](FACTORY-LIFECYCLE-QUALIFICATION-2026-12-16.md).
