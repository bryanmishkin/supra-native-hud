# Verified private car-evidence recovery — 7 December

Engineering report commit: `c15b6e5de57580c66ae7691217db99edaa2f0aa3`, pushed on `v2-ux`. Installed repaired V2.1, rollback, startup, firmware and V4 remain unchanged. All collection and car work is finished; owner returned inside.

## Saturday surviving originals

[Private Saturday bundle](https://drive.google.com/file/d/1Ox7Ql6_OSGnfNkdpa-uYg2_PeQ1MDhp8/view):1988064bytes, SHA256 `3c7c457a20190094ea61383a8abfdb6701505850d6ee85f901a105bcad93642e`. Fresh Drive download matched; ZIP CRC and all395 mapped file lengths/SHA256 values verified. Drive metadata shows unshared/owner-only visibility. See [coverage and limitations](V2-1-SATURDAY-LOGS-2026-12-07.md); this archive does not contain four complete drive histories.

## Gear, drive and cable-check originals

[Private supplemental bundle](https://drive.google.com/file/d/1mFFr2uRRweqNLIJ6L7prv5z_e7uVV5P7/view):12415173bytes, SHA256 `552a959af18b7e2f37a71e8e7cacf276148480b218ee2eaaaad545480ccaad49`. A fresh Drive download matched the archive bytes/hash, passed CRC and verified all437 mapped files by length/SHA256. Drive metadata shows unshared/owner-only visibility.

Includes original failed and successful gear windows, owner labels, preflight/final-health observations, the Mac-only collector source, all compressed original read snapshots and ordered events, the acceptance-read timeout, before/after cable observations, failed SSH reuse and successful reconnection, analyses, initial bundle verification receipts, complete engineering source.tar and incremental Git bundle. Original-byte hashes inside snapshot events were independently verified after decompressing each saved payload. The first packaging failure used a hash-only bundle endpoint; it produced no upload. Its source/failure are retained, and using HEAD at the same engineering commit produced a verified bundle.

The incremental bundle requires base `c967f37eef2699e41ddc893405f88a35b6518131`; `git bundle verify` passes and exposes engineering HEAD `c15b6e5de57580c66ae7691217db99edaa2f0aa3`. This recovery checkpoint adds the final receipt after the source archive; it is not falsely included inside that earlier archive.

Local recovery directory: `outputs/car-evidence-backup-20261207/`; receipts `local-verification.json` and `drive-verification.json`. Original roots: `outputs/manual-gear-car-20261207/`, `outputs/boost-drive-20261207/`, `outputs/boost-cable-check-20261207/`, plus separately backed-up `outputs/saturday-logs-20261207-101014/`.

Restore content-addressed MANIFEST entries into a **new private Mac workspace** and verify every length/hash before use. Do not overwrite original evidence or execute collectors automatically. This is local evidence/source recovery, not a deployment procedure. No firmware, profile, raw vehicle record, credential or proprietary executable was committed to Git. The private archives remain private.
