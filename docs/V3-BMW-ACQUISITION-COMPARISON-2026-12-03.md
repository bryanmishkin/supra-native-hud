# Verified BMW receiver acquisition and first comparison — 3 December 2026

**4.59.40 receiver extraction succeeded.** All44 selected bin/XML members passed exact member-set, size, CRC and SHA-256 checks:216,391,074 bytes. The downloader's saved state recorded all7,067 pieces present and a completion timestamp;64 distributed torrent-piece hashes also passed. Whole-archive validation is not claimed. No unrelated archive files were extracted.

Original archive: `PSdZData 4.59.40 Full.7z`,118,563,015,125 bytes. Private verified inputs: `outputs/v3-bmw-45940-verified-2026-12-03/verified/psdzdata/swe/swfl`. The manifest records exact per-member hashes. Earlier failures involved unfinished input; the extraction command did not require a syntax change.

## Acquired families

| Family | Units including companion assets | Versions |
|---|---|---|
| G30 High | 3313–3316 | 004_040_011,005_010_007 |
| G30 Mid | 3317–331B | 006_002_004,006_016_000 |
| Rolls-Royce | 51D6–51D9 | 008_000_000 |

This completes acquisition of the exact High005_010_007 and RR008_000_000 inputs documented by the existing emulator. Mid005_012_002 remains in the other, still-incomplete archive; newer Mid variants are not silently substituted for its pinned emulator setup.

## Executed binary comparison

`tools/firmware_pipeline/compare.py` decoded177 flash segments,348,454,912 bytes, with strict source bounds and exact output lengths. It found11 groups of identical flash segments and39 segments containing indexed research markers. No padding/truncation was used to conceal a decoding discrepancy.

`boot_compare.py` assembled five graphics variants from verified segments and extracted48 unpatched NORboot sections:16 from each High version and16 from RR. No `--patch` option was used. Mid uses a different image layout; the existing `integrity_image.py` reconstructed its two RAM layouts separately and produced section lists, without emulator patches. These are static reconstructed images, not boot/execution proof.

Initial concrete differences:

- High005_010_007 and RR008_000_000 share the188,416-byte section at49490000 byte-for-byte. Both contain `__ghs_VFSClientConnection`; they also have three other identical substantial sections at494C0000,49510000 and49560000. This supports comparing a shared support implementation against distinct graphics applications; a string is not evidence of an external VFS service provider.
- High graphics applications contain24 `TestBmp` marker occurrences after boot decompression. RR's graphics application contains none of that exact marker, while retaining6 `MaskImage` and36 `Composite` occurrences. This makes RR useful for investigating alternative consumers rather than presuming the same TestBmp path.
- `SDCardDev:a` appears in a boot section of each High/RR image. This establishes retained filesystem-related code/data, not an externally mounted content path.
- No substantial boot section is byte-identical to the existing Supra008 boot-section collection. The six matches across three variants are only8-byte constant sections and must not be reported as shared application/kernel implementations. This is a new BMW-versus-Supra comparison, not repetition of the eliminated Toyota004/008 comparison.

These findings start the native comparison; upstream callers, registered handlers and external consumer admission are not yet established. No new externally supplied full-area HUD rendering is claimed.

## Reproduction

From the repository, using the isolated project output directories:

```sh
HMIEMU_NRV2B=/absolute/path/to/nrv2b python3 tools/firmware_pipeline/compare.py --selection ../../outputs/v3-bmw-45940-verified-2026-12-03 --unpacker ../hmiemu-reference/hmiemu/setup/swfl_unpack.py --out /new/private/comparison
python3 tools/firmware_pipeline/boot_compare.py --comparison /new/private/comparison/comparison.json --norboot-tool ../hmiemu-reference/hmiemu/setup/norboot_unpack.py --out /new/private/boots
```

The two Mid graphics images were then passed to the existing `integrity_image.py` with `-l`; layout logs and reconstructed images are retained privately. The supplied reference scripts themselves were not edited.

Private evidence also lives in `outputs/v3-bmw-45940-comparison-2026-12-03` and `outputs/v3-bmw-45940-boots-2026-12-03`. Firmware bytes are excluded from Git. Eight protected original hashes remain unchanged. Installed V1/V2, receiver firmware, startup files and the physical car were not modified or connected to.
