# Full local archive and numeric publication audit — 30 November

The owner supplied `Toyota S18T_PSdZData 4.51.24 Full.7z` in Downloads. It is 7,816,282,066 bytes, SHA-256 `13945b42c82edd4f42b46bb2d76f7307758d2b44b08e88783be3efe19508d0e7`. The 7-Zip directory is readable and selected extraction completed successfully. This is not a claim that every unrelated member was extracted or individually verified.

All four receiver firmware binaries and four XML companions (`00005ffb` through `00005ffe`, `008_000_000`) match the previously recovered Drive files byte for byte. The existing 008 proofs therefore use the same receiver input as this full local archive. Four accompanying `.bsw` files are empty placeholders.

The extracted mainseries content contains 138 ODX diagnostic-definition files, 480 locally defined diagnostic services, and 41 ODX flash-description files. `IC_MID__BO_G4_S18T__EV` inherits `DKOMBI2`; its own diagnostic definition contains no local service. Exact ID-REF traversal of parent and import references reaches 16 layers and 221 local service definitions, with zero unresolved references. These counts do not evaluate service exclusions or overrides. Both the archive's global and local template marker files are empty.

The earlier claim that five base definitions were missing was an inventory error: document-name lookup did not handle layer references correctly. All five files are present in the supplied archive and extracted tree. `tools/audit_hud_odx_inheritance.py` resolves actual layer IDs, including protocol and shared-data layers. No additional firmware or archive is needed to correct this result.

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


## Reproduce the corrected inheritance audit

```sh
python tools/audit_hud_odx_inheritance.py --root /private/extracted --output /private/diagnostic-inheritance.json
```

The reachable definitions have no matching image/display/HUD service name or description under the recorded term search. This is an inventory result, not proof that every possible graphics interface is absent. No diagnostic request, coding change, programming operation or vehicle connection is performed.
