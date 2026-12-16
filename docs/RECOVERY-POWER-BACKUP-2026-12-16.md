# Verified private recovery — 16 December 2026

Engineering source `5799191a08ceaad389b6fbcccffb3255ef24366d` is pushed on
`fix/power-stability-20261216`. Installed 2.4.6-frame-stability is unchanged.
The offline 2.4.6-recovery-records pair, exact installed rollback, build logs,
test evidence, failed attempts, source snapshot and handoff are retained locally
and in the private owner-only Drive folder.

| Artifact | Download/readback verification |
|---|---|
| [M32 installation and HUD/system evidence](https://drive.google.com/file/d/1VAZk5aX64XXnHcgQ6b0QIK40k6urW6GU/view) | 34,498,189 bytes; all 1,097 manifest entries; SHA-256 `f98c42164bbcd7b1825450870c3b3499d275ac2e9e2f11ce1cd4c00a5d5e603d` |
| [M33 recovery/demand correction](https://drive.google.com/file/d/1jjMSZwcgwBjdxABVTPCWNAU2d5HgUI14/view) | 22,755,947 bytes; all 1,322 entries; SHA-256 `1c7a853057ffb05b545d3cec78f6ba534ece7370ff30dffc550ad2e4175ed218` |
| [Cumulative index M33](https://drive.google.com/file/d/1-1wy0lJiTkCqGT5Uhih0M5Dz5my0SIJy/view) | 20,609,331 bytes; 33 archives / 33,975 members; SHA-256 `c8ea54449c89095b4015a00c1f51ce1626ad3b379250c6631e3b3c38f73d074d` |

M33's nested source archive matches the engineering commit and all 1,888 source
members were checked. Its final upgrade ZIP was independently read back and its
54 interruption/rollback cases passed. It includes unchanged menus and exact
installed rollback; no installation has been performed. The source snapshot
precedes this backup-receipt-only commit.

Unsanitized process core memory, opaque persistence/authentication state,
restricted OEM inputs/libraries/disassembly and connection credentials remain
local. Their omission is explicit; this is not a claim that every collected
byte is in Drive. Local originals were preserved. No public release changed.

[Machine-readable receipt](evidence/recovery-power-backup-20261216.json) ·
[Findings and limits](STABILITY-POWER-FINDINGS-2026-12-16.md) ·
[Future authorized session](NEXT-RECOVERY-RECORDS-2026-12-16.md)
