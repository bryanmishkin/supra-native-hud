# Dual startup evidence recovery — 19 December 2026

Engineering commit: `af76aec9c2c2eafb2382fb890ae288a3eb02e731`, pushed on
`fix/dual-recovery-integration-20261216`. The following checkpoint adds this
recovery record only. Installed HUD, vehicle, settings, startup and firmware are
unchanged. The review kit remains disabled pending two uninterrupted full boots.

[Private cumulative artifact index](https://drive.google.com/file/d/1LrurKisE3AqxONRMQ76xNxwNjpeueRRy/view)
contains47 archives and40,767 indexed members, including the prior37 archives.
The index is23,819,353bytes, SHA-256
`d5da841cd6ec0f733dad5cc0c92354da40f963d9196bf5849e63b9d743e17919`.
Its downloaded bytes match the local original exactly. All ten new archives
M38–M47 were downloaded and hash-checked; every member matched its manifest.
Each embedded source archive also matches `git archive` of its recorded commit.
Drive reports owner-only access for every new archive and the index.

[Review handoff, source and exact rollback](https://drive.google.com/file/d/16YExKtBGzHSSARG3ZrtGlXuZuxI_7sTm/view)
contains the disabled package, current findings, unapplied serial qualification
runner, ledger and prior readback receipts. M47 is9,539,738bytes, SHA-256
`9dd6178bd1ed418a2d4ad2e63c35b77b13d8b201240bad48230bac964291eb11`;
all119 manifest entries were verified after download. The package's13 offline
phases and exact component/rollback hashes pass. It has no qualifying receipt
and cannot activate the trial. This is not a car-ready package.

[Native GPIO evidence](https://drive.google.com/file/d/1g1r_X5CxNjafxe51bLZzeuKyldxpJzBY/view),
[isolated emulator build](https://drive.google.com/file/d/1gxjGIZU6o_9p1Vvggf18aarXm93jOreY/view),
[interrupted first run](https://drive.google.com/file/d/106vLLhG0gVEKCZazSL1rsW8uYTrCH8Je/view),
and [subsequent source/sleep failures](https://drive.google.com/file/d/1VaI-mSI_VWQeglA7IgS46xhItUpKrImO/view)
retain the unsuccessful controls as well as startup successes. Firmware,
profiles, native disassembly, licensed runtime inputs and credentials are excluded
from these archives and public Git. Local originals are preserved.

The next gate is documented in [the startup report](DUAL-STARTUP-2026-12-19.md):
keep the Mac open/awake, then execute both full serial qualification runs with
unchanged thresholds and exact display cleanup. All owned experiment processes
were closed at this checkpoint. No vehicle action is authorized or needed to
resolve this gate.
