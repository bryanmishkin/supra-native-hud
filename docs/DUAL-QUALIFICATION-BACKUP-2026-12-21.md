# Qualified dual-display trial recovery — 21 December 2026

Engineering commit: `8fbd1d16523c0b4df46c56cb6ebff9deb7786d57`, branch `fix/dual-recovery-integration-20261216`. The following checkpoint adds this retention record only. Installed HUD, settings, permanent startup and vehicle remain unchanged.

[Qualified trial, exact rollback and handoff](https://drive.google.com/file/d/1F88GDavAR6XM1pEODeaeBz3PNMz0i6yq/view) contains the source snapshot, two-run qualification receipt, complete package, screenshots, package checks, failed initial rehearsal invocation, corrected rehearsal evidence and prior download receipts. Archive M57 is 10,854,339 bytes, SHA-256 `f464d8058492fbcd597bd74b4c0a421450389fece7d174a5f14d318832e556d5`; all 148 manifest members match downloaded bytes.

Inside it, `evidence/trial-kit-20261221.zip` is the standalone trial package: 1,125,393 bytes, SHA-256 `05a43ae6d02adf84d677e78784774cd82341e0c79873731ef1ca0df4ea4619bf`. The nested archive passed CRC and every member matches the separately indexed package tree. All 13 offline phases, 110 interrupted transaction cases and 15 refusal cases pass. Actual manifest admission allows `activate-trial` and refuses permanent `activate`.

[Cumulative artifact index](https://drive.google.com/file/d/1mIJIQch2ud-gIAizM5U_rIgPa7rwVmle/view) preserves the prior 47 archives and adds M48–M57: 57 archives / 42,962 indexed members. The index is 25,440,496 bytes, SHA-256 `3459bc20e88ed508bcd95e5e0932c744df12f761bd5923dd811743c8899981f6`; downloaded bytes match exactly. All ten new archives and their 2,195 manifest entries were downloaded and checked. Each embedded Git snapshot matches `git archive` of its recorded commit. Drive metadata shows owner-only access for every new archive and the index.

Original emulator logs, complete phase images, guard/worker evidence and source publication records are split across the referenced archives. OEM receiver images, private profiles, licensed SDK/runtime libraries and credentials remain excluded. Local originals and prior failed investigations remain preserved.

This is a **bounded stationary trial only**, under the [current handoff](DUAL-QUALIFICATION-2026-12-21.md). It does not authorize vehicle access, prove physical cluster routing, resolve the whole-HU restart or battery warning, or permit permanent installation.
