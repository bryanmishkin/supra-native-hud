# Incoming BMW download verification — 3 December 2026

**Owner clarification:** uTorrent displays100% for4.59.40 but still shows time remaining. Treat it as still downloading; do not infer a permanently corrupt completed archive. Wait for actual completion before repeating extraction. A force recheck is only warranted if integrity failures persist afterward.

**Command validation:** the exact selection matches44 archive paths; the same pipeline successfully extracted and CRC-verified all44 paths from a known-valid solid control archive, excluding unrelated content. A direct macOS bsdtar extraction was also started and then stopped when the owner clarified download status; no independent-extractor success/failure is claimed. The real7-Zip retry again returned data errors while input was incomplete. Private record: `outputs/v3-firmware-45940-retry-2026-12-03/command-validation.json`.

After the owner reported one completed download, both local archive directories were inspected and only related receiver payload/XML pairs requested for extraction. No complete archive extraction, vehicle operation or original modification occurred.

| Local archive | Selected files | Selected bytes | Result |
|---|---:|---:|---|
| PSdZData 4.59.40 Full.7z | 44 | 216,391,074 | Extraction data errors; no verified manifest |
| v.4.14.14_PSdZData_Full.7z | 70 | 326,990,819 | Extraction data errors; no verified manifest |

The older directory now lists G30 Mid3318 **005_012_002**, the exact missing emulator version, plus005_014_000 and006_002_004. High3314 includes004_040_011,005_005_003,005_007_103; RR51D7 includes003_005_002 and003_008_002. The newer directory supplies High005_010_007 and RR008_000_000 entries. These are directory findings, not verified binary acquisition.

To distinguish archive-tool errors from incomplete/wrong local bytes, 64 distributed pieces per archive were checked against the corresponding supplied torrent's SHA-1 piece hashes. Both file lengths equal their declared torrent length, but sampled pieces mismatch:

- 4.59.40: piece2467 (one of64 sampled).
- 4.14.14: pieces2224,6006,6673,7563,7786,10678 (six of64 sampled).

This is not whole-file verification and does not count every missing piece. It establishes that both files currently differ from their torrent payloads; preallocated final file length is not completion evidence. A completed status needs a downloader force recheck/repair. A still-downloading archive simply needs completion. The downloader's saved resume records also retain missing pieces, but may lag live state; those records alone were not treated as proof.

An earlier downloader log records a disk-full error, but83GiB was free during this verification. The historical error is not asserted to be the current cause. No files were deleted or download settings changed.

Private evidence: `outputs/v3-firmware-completed-2026-12-03/` includes selection plans, extraction logs, `piece-check.json`, reproducible `check-pieces.py` and acquisition status. Failed partial payloads are excluded from backup. Native comparison has not run against invalid inputs. The existing compiled stock decoder is ready for verified input.
