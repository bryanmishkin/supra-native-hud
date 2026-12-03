# BMW archive retention and deletion readiness — 3 December 2026

The identified inputs for the current G30 High, G30 Mid, Rolls-Royce and related High-M receiver investigation have been retained independently of the two full PSdZData archives. This is a scoped research retention set, not a copy of every unrelated ECU in the releases.

## Coverage

- Receiver applications, function-processor firmware, NOR/NAND companion assets and matching XML descriptions: all available versions for the identified families in both archives.
- Bootloaders and separate flash loaders identified from the factory family descriptions: High161B/1975, Mid1976/1AF3, RR51D4/51D5; High-M4CE9/4CEA and4CEB–4CEE applications/assets.
- All available CAFD coding files in both releases, S15A/S15C/RR21 family databases and descriptions, mapping metadata and supporting KIS libraries.
- Complete original archive listings, per-file extraction manifests, sizes, CRCs, SHA-256 hashes and original-path mappings. Empty placeholder markers are catalogued in listings; they are not treated as firmware payloads.

The listing-to-retention audit covers25 identified component IDs and finds **76/76 binary/XML members retained from4.59.40 and126/126 from4.14.14**, with no missing available entries. The broader retained metadata maps15,381 source paths to13,044 unique payloads. Unrelated BTLD files were conservatively extracted locally during dependency identification but excluded from the compact research backup.

## Older archive result

The older archive's70 original receiver bin/XML files passed size, CRC and SHA-256 checks (326,990,819 bytes). All282 flash segments decoded with exact lengths (558,727,168 bytes);80 unmodified NORboot sections were unpacked from High/RR variants. The exact Mid005_012_002 image was reconstructed without patches: base40011000,135,168,468-byte RAM layout. This establishes input availability and static decoding, not new runtime/full-area rendering proof.

## Recovery and cloud verification

Local bundle: `outputs/v3-bmw-archive-retention-2026-12-03/receiver-retention.zip`.

- Size:2,472,168,124 bytes.
- SHA-256:`2922389b477ac30462b7b5b7b551e1a132774979584e75a7cfcef3567f92e7e5`.
- Every unique ZIP payload was read back and SHA-256 checked against its verified source manifest.
- The ZIP is stored on Drive as34 numbered parts; every Drive part's size and MD5 matches local bytes. No sharing permissions were added.
- `drive-index.json` records part order, hashes, Drive URLs, and download filenames. `coverage.json` inside the ZIP maps the stored content hashes back to original source paths.
- The restore tool and retention tests pass, including duplicate-payload recovery. Ten firmware-related unit tests pass. Eight protected original firmware/application hashes remain unchanged.

The recovery-control backup link is recorded in the companion backup receipt. It contains the index, restoration script, dependency audit and comparison reports. Download all34 linked parts into one directory alongside its `index.json`, then run:

```sh
python3 restore_retention.py --index /path/to/index.json --out /new/path/restored-receiver-files
```

The tool validates every part and the reconstructed ZIP, then verifies content hashes and recreates source paths. It accepts both the original numbered filenames and Drive's prefixed download filenames. The destination must not exist. Input parts are never deleted.

## Files eligible for removal once the recovery-control receipt is verified

Only these original full archives are covered by this checklist:

- `/Users/bryanmishkin/Downloads/PSdZData 4.59.40 Full.7z`
- `/Users/bryanmishkin/Downloads/v.4.14.14_PSdZData_Full.7z`

Their combined file size is236,131,395,414 bytes (about236GB). Keep the retained output directories and recovery index. Both listed original archives were deleted on3 December after rechecking the retained ZIP SHA256. Measured free space increased236,277,600,256 bytes (236.28GB decimal). The original file sizes totaled236,131,395,414 bytes; the small difference includes concurrent filesystem accounting. The Toyota archive, torrent metadata, retained outputs and recovery files were preserved. Private receipt: `outputs/v3-bmw-archive-removal-2026-12-03.json`. Installed V1/V2, receiver firmware and the car remain unchanged.

This does not promise preservation of arbitrary future investigations into unrelated BMW control units. It preserves the complete identified receiver/component scope and supporting metadata needed for the current work.
