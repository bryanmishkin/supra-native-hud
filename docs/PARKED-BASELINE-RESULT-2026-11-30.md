# Parked read-only baseline — 30 November 2026

The current readiness addendum governed this pass. No V1 pause, replacement, candidate execution, bitmap test, factory TestBmp activation or diagnostic-session change was performed. Temporary SSH access was reopened with the existing utility and the saved host key verified.

## Machine evidence

- Fresh QNX hu-omap ARM identity and network configuration captured. Pre- and post-capture both passed all 15 installed-file comparisons against the repaired V1 baseline.
- V1 remained healthy: worker starts stayed at one, worker running true, quarantine false, clean stops zero. Recorded frames advanced from 983 to 2386 and sample timestamps from 245054 to 548400 ms; sampled RPM was 656 and 658 respectively.
- The exact `/usr/lib/ldqnx.so.2` was read twice, byte-identically: 490310 bytes, SHA-256 `7d1199d75bd1187dc3e1842fa89320e9eb82d7215ccf4ce251edcf033cf46baf`. It is an ARM ELF32 shared object. This closes the missing-artifact gap only; candidate runtime compatibility and execution acceptance remain pending.
- Logical head-unit address 0x63 returned a positive F101 firmware inventory. F197, F187 and F189 returned NRC 0x31, consistent with their historical unsupported responses.
- One ordinary `22 D0 31` read returned **`62 D0 31 FF 00`**. D031 is now observed available on this target through the ordinary read path. No elevated session, unlock, retry or mutation was used. Neither byte is established as actual or recommended gear; do not decode this as a validated gear signal.

## Human observations and limits

Owner confirmed parked outdoors, engine running, V1 updating, and explicitly reported “Normal displays; no warning message or overlay.” After the D031 read, owner reported **neutral**, **no recommendation shown**, and estimated brightness **66–75%**. Exact brightness and HUD mode remain unknown. This is one owner-labelled parked observation, not a multi-state gear correlation.

No new drawing was introduced, so no experimental resource cleanup or V1 restoration was needed. Post-capture verifies preservation and running health, not universal warning coexistence or drive endurance. The larger-canvas resource ownership, withdrawal and warning-coexistence gates remain in force.

Raw captures, installed files and the recovered proprietary loader remain private in the session archive, not Git. Session identifier: `car-baseline-2026-11-30-103955`.
