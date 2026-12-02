# Track A: related receiver firmware acquisition

No additional G30 or Rolls-Royce receiver binary was acquired. Consequently no new cross-family native service execution is claimed. This pass searched retained archives and the firmware's Drive parent folder, verified exact version requirements against the implementation source, and checked official acquisition channels. Existing 004/008 identical-kernel comparisons were not repeated.

## Exact targets and provenance

The retained HMIEmu checkout is from `https://github.com/st1ng/HMIEmu.git`, commit `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`. Hashes of the six relevant family documents/recipes are recorded privately. This is primary evidence for that emulator's implementation requirements; it is not a BMW-signed archive manifest.

| Target | Exact evidence-supported version | Companion inputs | Release provenance boundary |
|---|---|---|---|
| G30 High graphics3314 | `005_010_007`; older004_039_004/004_040_011 also described | 3313 function processor,3315 NOR assets,3316 NAND; each with original matching XML/container metadata | Local source discusses PSdZ4.59.40 and these units, but no retained archive manifest independently proves the precise3314 version-to-release mapping. Do not buy/download an arbitrary current release assuming it contains this version. |
| G30 Mid graphics3318 | `005_012_002` explicitly pinned by setup and link tables; recipe also mentions006_016_000 kernel locations | 3317 function processor,3319 assets,331A NAND,331B optional helper (005_012_000 documented) | Described as2018data; exact PSdZ release number is **not established**. Source says4.59.40 contains only empty `.bsw` markers for3317–3319. |
| RR graphics51D7 | `008_000_000` | 51D6 function processor,51D8 NOR,51D9 NAND at same documented008version | Source explicitly reports these payloads in PSdZ4.59.40. Still requires actual payload/metadata hashes before treating acquired content as verified. |

An empty `.bsw` marker, database version entry or XML description is insufficient for binary comparison. Minimum static work needs the graphics SWFL plus its original XML; full lifecycle/emulator testing needs the companion assets and function-processor input as well. Exact versions must be derived from each acquired member, not an archive's marketing name.

## Executed existing-data search

- Reused the fresh complete Toyota4.51.24 listing: no3313–331B or51D6–51D9 entries. This archive supplies the Supra008 images already tested.
- Searched actual local Downloads/workspace filenames. No matching G30/RR payload located; the only local PSdZ archive identified is the Toyota archive. No external volume is mounted other than the system volume.
- Inspected central directories of408 retained ZIP archives, excluding toolchain/dependency caches. Broad331x matches were reviewed and are capture sequence numbers or a vtable-address report, not firmware. Nested archive payloads were not recursively extracted by this pass; prior expanded research is covered by the existing workspace audit.
- Read metadata of the already recovered receiver008 Drive file and fully paginated its parent folder: two pages,781direct children, no continuation token. Found the same Toyota archive and existing Supra research archives, no matching related receiver image or differently named PSdZ package. This is not a recursive whole-account absence claim.
- The legacy Drive search was observed applying a document-oriented MIME filter, so its empty archive searches were **not** used as evidence of absence. Direct folder pagination includes ZIP,7z and binary entries and supplied the meaningful result.

## Official external acquisition check

BMW's current [TIS user guide](https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf) identifies separate BMW,MINI and Rolls-Royce account/subscription portals for North America, and an [AOS portal](https://aos.bmwgroup.com/) for other regions. It describes downloading the ISTA client and programming data through those services. Public pages did not expose an authenticated download or historical manifest for the exact targets above. Its usage/redistribution terms must be reviewed for the intended research use; no entitlement was assumed, account created, subscription purchased or license accepted.

The [BMW portal](https://bmwtechinfo.bmwgroup.com/tisUI/) presented only its application loader to the public web fetch. That is a rendering boundary, not proof that a specific user's browser is signed out. We have no observed authenticated programming-data session or supplied entitlement in this investigation. Official-domain and exact-unit web searches produced no usable public payload or authoritative historical release inventory. No third-party mirror, access bypass or speculative download URL was used.

## Acquisition gate and next executable comparison

Track A can resume when a legitimate source supplies the target graphics SWFL/XML or an entitled official download with a verifiable member manifest. The exact blocker is **input availability/provenance**, not failure of the native comparison tooling. An official current subscription alone is not proof that historical3318payloads remain available.

Once supplied: hash originals; decode into a new private directory; inventory complete boot modules; map the VFS acquisition/provider and service registrations; compare actual named-package consumer callbacks with008; execute only newly identified native lifecycle candidates in an isolated emulator. No physical receiver operation is needed. Vehicle captures cannot substitute for these related firmware binaries.

Private evidence: `outputs/v3-track-a-2026-12-02/reference-provenance.json`, `local-zip-search.json`, `drive-folder-coverage.json`. No firmware, V1/V2, vehicle state or originals changed.
