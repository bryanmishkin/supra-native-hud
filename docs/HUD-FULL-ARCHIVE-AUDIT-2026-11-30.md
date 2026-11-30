# Full local archive and numeric publication audit — 30 November

The owner supplied `Toyota S18T_PSdZData 4.51.24 Full.7z` in Downloads. It is 7,816,282,066 bytes, SHA-256 `13945b42c82edd4f42b46bb2d76f7307758d2b44b08e88783be3efe19508d0e7`. The 7-Zip directory is readable and selected extraction completed successfully. This is not a claim that every unrelated member was extracted or individually verified.

All four receiver firmware binaries and four XML companions (`00005ffb` through `00005ffe`, `008_000_000`) match the previously recovered Drive files byte for byte. The existing 008 proofs therefore use the same receiver input as this full local archive. Four accompanying `.bsw` files are empty placeholders.

The extracted mainseries content contains 138 ODX diagnostic-definition files, 480 locally defined diagnostic services, and 41 ODX flash-description files. `IC_MID__BO_G4_S18T__EV` inherits `DKOMBI2`; its own diagnostic definition contains no local service. The supplied inheritance graph resolves eight containers and references five additional base definitions not present among the extracted ODX-D files. Both the archive's global and local template marker files are empty. These omissions limit the inventory; they do not prove firmware capabilities absent.

A case-insensitive search of all 480 service names/descriptions for bitmap, image, picture, display, head-up, windshield, Anzeige, Bild, Grafik, graphic and HUD found no matches. This programming-data inventory has not established an external custom-image binding command. No diagnostic service was executed, and unrelated programming or authentication functions are not candidates for this display task.

## Native two-buffer update proof

`tools/verify_hud_perf_publication_008.py` executes native image insertion (`0x2b2f10`), lookup (`0x2b365e`), pointer swap (`0x2b211c`) and write-state reset (`0x2b3960`) with distinct synthetic states and the original 408×132 performance HUD A/B artwork.

The passing assertions establish:

- Insertion into the write buffer remains absent from read-buffer lookup until swap.
- First swap publishes A.
- The same ID accepts B in the other buffer while lookup still returns A.
- Second swap publishes B with exact encoded bytes.
- Resetting the inactive buffer preserves visible B; swapping to that empty buffer makes lookup absent.

This qualifies the earlier numeric-cache result: an existing ID keeps its first bytes **within one cache state**. It does not imply that the same ID cannot change through two-buffer publication. Here “visible” means available to the native read-buffer lookup, not rendered on a windshield.

Reproduce from the repository root:

```sh
python3 tools/verify_hud_perf_publication_008.py \
  --image /absolute/path/to/5ffc-49800000.bin \
  --output /absolute/path/to/native-publication.json
```

The exact main-image hash is enforced. The fixture calls functions in the stated order; actual external scheduling, admission, renderer binding and optical output are not proved. The shared reset invalidates all identities in that state and is **not** an owned-resource car cleanup command. No new vehicle test is admitted by this result. Continue the external binding investigation; do not repeat completed factory patterns or strip/Hz tests. V1 files and vehicle state were not changed.

Private evidence includes the full archive directory, extraction logs, archive hash, eight-file comparison, diagnostic inventory and native publication report. Firmware and OEM definitions remain outside Git.
