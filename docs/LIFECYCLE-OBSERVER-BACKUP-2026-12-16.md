# Verified observer recovery archive — 16 December 2026

Branch: `feature/lifecycle-observer-20261216`. Observer implementation/kit commit:
`378defd9773cc17c4dfa5e99026dc5d0734bfaa4`. Final validation/source checkpoint:
`8e0289e468eed288b02b3bdfde2f255e1e70ff80`. Remote Git was verified at that checkpoint.
Subsequent receipt-only commits do not change the archived implementation or kit.

The actual QNX observer and exact offline-prepared launch/stop plan are retained.
This is ready for a brief native service qualification before bounded observation;
no target execution, physical shutdown/wake proof, or battery repair is claimed.
Installed HUD, settings, startup, firmware and earlier recovery kits are unchanged.

| Artifact | Verified result |
| --- | --- |
| [Supra-Lifecycle-Observer-M35-20261216.zip](https://drive.google.com/file/d/1Ff8o3qEbpqCRPiwfLZ9ZexMMQJasK3cw/view) | 7,829,010 bytes; 402 manifested entries |
| Archive SHA-256 | `36ae7bb768448eb7d584d8c8926fb291dbadac4ccfbe3ccde7336f5439054320` |
| Manifest SHA-256 | `bde3331020f8157f940d9ec500e64b6c1d33dd3449b9a4ef9054e2cf07873aef` |
| [Cumulative artifact index M35](https://drive.google.com/file/d/1s5XFXvwiWY1IA4lb6Tk3UCw4ManOJ3kk/view) | 21,211,988 bytes; 35 archives; 35,303 members |
| Index SHA-256 | `14283e810adbfb0fa95c0536599806eb9db8ec6d321ac725ec470208b6a9ad47` |

Both uploads were downloaded back. Archive size/hash, ZIP integrity, exact entry
set, manifest hash and every member's size/hash matched. The downloaded index's
size/hash and archive/member counts matched. Metadata reported both files unshared
with only the owner's user permission. Upload success alone was not verification.
The source TAR's 1,910 entries were compared to their exact committed Git blobs.

The archive contains the source snapshot/patch, final observer kit, project-owned
QNX/host binaries, compiler/static audit results, 14 final host process tests,
six native callback cases with disclosed framework/OS boundaries, final worker
coexistence measurements and earlier failed/superseded controls. Intermediate
host executables are not mislabeled as final-source builds. The original pre-edit
source from the first rejected host compile was not retained; its failure metadata
states that limitation. All test event records are offline fixtures.

The final observer binary SHA-256 is
`8b3802dd0fba5db6378cd3c7b70a371b41a94b7d229157272110211fa72d5583`.
The nested `evidence/observer-kit.zip` is 29,521 bytes, SHA-256
`159a92080d5f7eee49042089887504a6c3e60ee2496ba1700438973a742f18e7`.

Original firmware/libraries, profiles, SDK/license inputs, credentials and raw
native disassembly are excluded. Local originals are preserved. Test symlinks are
not followed into other files. Prior installed rollback and the separate prepared
stabilization kit remain in [M33](https://drive.google.com/file/d/1jjMSZwcgwBjdxABVTPCWNAU2d5HgUI14/view)
and [M34](LIFECYCLE-BACKUP-2026-12-16.md); this is not another HUD installation package.

Local readback receipts are `outputs/lifecycle-observer-20261216/archive-M35-verified-receipt.json`
and `index-M35-verified-receipt.json`.

[Observer qualification](LIFECYCLE-OBSERVER-2026-12-16.md) ·
[Next-car procedure](NEXT-LIFECYCLE-OBSERVER-2026-12-16.md).
