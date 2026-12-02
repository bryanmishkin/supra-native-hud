# V3 evidence coverage audit — 2 December 2026

External custom 408×132 artwork admission is still unproved. This audit distinguishes a file being available, its contents being inspected, native code being exercised with fixtures, and a real end-to-end stock path. No vehicle connection, receiver write, firmware flash or installed V1/V2 change was performed.

## New findings that change the research record

1. The earlier composite caller scan used two interior instruction addresses as candidate entries. That empty result cannot establish missing callers. Corrected entries reveal a complete native chain from named-provider slot+0x104 through the composite cache and type dispatch. Thirty-six original ARM dispatch cases and eight exact call-site assertions now validate this internal chain. It still requires a provider-owned source.
2. Captured HU boot decompression exposes the real QNX startup/configuration chain. All three configured SOME/IP/DSI files already exist locally. The full HU package also supplies the default broker and QNET configuration; a generic request to recapture those files would be premature.
3. Twelve overlapping 004/008 runtime sections are identical, including the complete kernel and secondary application. They are not independent alternate implementations of VFS.
4. The private emulator storage ZIP matches the existing lab images exactly; it supplies no new physical receiver filesystem or coding dump.
5. The loose/ZIP capture corpus contains no previously hidden ZIP-only PCAP. Gold Master integrity passes and its actual source/wire traffic establish the numeric custom-bitmap path, not named package admission.

## Newly recovered package-admin lead: executed to its boundary

Default broker configuration revealed TemporaryPackageAdminServer/CommonPackageAdminServer. We extracted the actual `OnOffHuOmapApp` server and `starterPackageCtrl` client from existing HU firmware. Server handler0x1340b4 requires an existing domain/package and temporary-admin permission; its request-state operation0x135380 sends a12-byte domain/package/state record through imported `CHBIODevice::devctl`, command0x800c050f. The original stock client independently passed five native execution cases (version/start/stop/requested/current), with explicit libc/QNX fixtures. It enumerates registered process packages before requesting state2/start or3/stop. This particular operation has no artwork filename, image content or receiver resource ownership field. The new lead was tested, not merely listed as future work.

Detailed reports: [cross-firmware](V3-CROSS-FIRMWARE-COVERAGE-2026-12-02.md), [HU/storage](V3-HU-STORAGE-COVERAGE-2026-12-02.md), [captures/Gold](V3-CAPTURE-GOLD-COVERAGE-2026-12-02.md).

## Inventory scope and terminology

The reproducible file index covers `outputs/` and `work/`, excluding development dependency trees, QEMU vendor/build trees and symlinks. It indexed 35,480 paths and found 134 relevant text documents by the six requested term families. Category counts overlap and include copies and derived artifacts; neither path count nor keyword matches mean semantic examination. Errors: zero. The full Toyota archive in Downloads was separately listed and compared.

| Indexed category | Paths | Interpretation |
|---|---:|---|
| Receiver/firmware-named material | 1,097 | Includes copied experiment images, not 1,097 independent firmware components |
| HU/filesystem material | 865 | Captures, reports and binaries; not a complete HU disk image |
| Emulator material | 14,634 | Source/configuration/evidence with vendor development trees pruned |
| Capture-related material | 5,719 | Includes decoded/derived records; actual PCAP totals below |
| Coding-related material | 466 | Files and reports matched by name; provenance must distinguish car from lab |
| Prior research text/JSON | 13,242 | Search index, not a claim that each report was read |
| Archive-named files | 550 | ZIP/7z/tar/compressed files, including duplicates |
| Gold/baseline material | 799 | Historical release copies and evidence |

Private machine inventories: `outputs/v3-evidence-coverage-2026-12-02/file-inventory.json`, `evidence-term-index.json`, and `inventory-summary.json`. Exact paths, sizes and categorized membership are retained. Text hit records carry SHA256 and line references; firmware/capture hashes are in their dedicated inventories.

## Evidence coverage matrix

| Evidence family | Actually inspected or executed | Available but not fully examined | Material missing evidence / consequence |
|---|---|---|---|
| Exact receiver008 | Previous 33 decoded flash segments and all16 NORboot sections checked; current cross-version scan hashes49 decoded/flash files; actual provider/caller instructions verified | Complete indirect-call and every service-method coverage is not established | An external writer of named source ownership remains missing; strings and internal addresses do not supply one |
| Receiver004 control | All16 retained runtime files hashed;15 filenames overlap with008;12 exact matches;96-byte VFS native prefixes compared | Full changed-main-application equivalence, candidate service-registry mappings | Identical OS/secondary bytes cannot provide a new alternate VFS server; changed main remains distinct |
| Full Toyota archive | Fresh complete3,598-entry listing matches retained listing;915 binary payload entries; receiver subset and HU members inspected | Many other ECU binary contents; original extraction directory has221 entries/four binaries, with additional HU extraction elsewhere | Archive breadth is not admission proof. Classify ECU roles before unrelated extraction; no matching G30/RR payload found in this archive |
| HU boot firmware | Seven originals verified;52 LZO blocks expanded; all29 regular imagefs files inventoried; boot script/sysinit startup inspected | Complete sysinit native execution and full on-disk HU environment | Boot image starts disk services; it is not a receiver GHS VFS server or a complete paired HU emulator |
| HU shared libraries/filesystems | Thirty captured libraries scanned/hash-pinned; actual Hmi remote files/DXS adapter work cross-referenced | Full native semantic analysis of all library exports; full HU disk contents | HU package/file paths are not presumed receiver paths |
| HU startup/service configs | Original and installed124-process configurations parsed;14 relevant dependency records; all three selected SOME/IP/DSI configs read; default broker/QNET recovered from package | Runtime broker registration and equality of packaged defaults to installed files | Static aliases are not complete registry: DSI comments allow unnamed/default services |
| Emulator fidelity | Existing audit code/results and current setup compared; all16 boot sections present; initialized SD/six-service observation reused | Every board peripheral, service startup condition, timing and coding equivalent to physical car | Negative service results cannot prove physical absence; existing full.bin has compatibility modifications |
| Private emulator storage | All12 ZIP payload hashes match manifest and current lab files | No additional physical storage dump hidden in this archive | Projector/configuration data remains synthetic/adapted where prior audit says so |
| PCAP corpus |162 loose PCAP-named paths/109 hashes;106 strict TCP parses;512 ZIP directories/239 PCAP members read; no ZIP-only hash | Full semantics of every opaque method; nested ZIP and tar/7z PCAP contents not recursively analyzed by this check; UDP/native IPC coverage separately bounded | Capture location/start time matters; no generic repetition of existing narrow traces justified |
| PiP handshake | Actual decoded24 selection events all460×237/selection1; native handshake/ownership source inspected | Uncaptured higher-level consumers; other physical sink routes | Handshake completion is not named TestBmp admission or windshield pixel proof |
| Coding data | Existing coding branch/native findings and captured/configured provenance examined | Every CAFD/ECU parameter and installed-vs-emulated values | Internal message numbers are not CAN IDs; configured lab values are not physical readback |
| V1 Gold Master |701 checksum entries pass; archived150×36 RLE/source and startup wire independently inspected | Gold is historical; it does not replace later supervisor baseline | Confirms custom artwork through B006 numeric slots8/9; no named-resource bridge |
| Related BMW framework | Retained G30High/Mid, RR and MINI architecture/setup/native address research inspected; version/asset distinctions recorded | Actual matching BMW receiver binaries were not located in workspace or Toyota archive | Exact related binary+companion assets would permit real cross-family service/caller diffs; source notes alone cannot |

## Cross-reference against the six admission mechanisms

| Mechanism | Positive evidence | Explicit gap |
|---|---|---|
| `__ghs_VFSClientConnection` | Two receiver client references; bounded acquisition/page/init trace; SD configured; original mount tables empty;004 OS/secondary identical | No demonstrated server registration, receiver external mount or request-serving contract |
| Named asset registration | Native package ownership/lookup/decode and factory init/main registration are established | No external producer supplies package bytes/owner to TestBmp's namespace |
| Package notifications | Initialized lifecycle processes replacement; previously bounded helper suppressed notifications and is not used as an absence proof | Replacement of retained active-GPU bitmap is different from rebuilding consumer; external named replacement admission absent |
| Serialized composite admission | Correct entries32ed3c/32f4ac; named-provider cache and type0x946 dispatch connected; alias/value callbacks established separately | Cursor/record/cast fixtures are explicit; no external serialized composite writer or complete admitted parse demonstrated |
| MaskImage | Real metadata descriptor, alias map, virtual dispatcher and typed-loader forwarding | Native property does not establish a remote setter; no external producer to that metadata/property is identified |
| Native consumer replacement | Debugger-free factory TestBmp switching and continuous custom Guidance updates already pass separately | These source namespaces remain unjoined; no claim that this audit rendered externally supplied full-area artwork |

## Corrected composite caller investigation

The prior saved `composite-upstream.json` searched `0x32ecb4` and `0x32f4bc`. ARM disassembly shows the former is an interior load in helper starting `0x32ec54`; the latter is an interior `BL` in the apply function starting `0x32f4ac`. The actual create function begins `0x32ed3c`.

Corrected chain, with exact instructions verified:

- Provider vtable `0xabf634`, slot+`0x104`, stores `0x2e9ec8` at`0xabf738`.
- That veneer adjusts context by`0x388` and branches to named cache getter`0x2f9dd8`.
- Getter calls resource builder`0x2ede70` at`0x2f9f64`; builder calls node wrapper`0x30f4c4`; wrapper calls typed create`0x31cfe4`.
- Type`0x946` reaches composite create`0x32ed3c` at`0x31d09c`. Composite apply reaches`0x32f4ac` at`0x31d1f8` through typed apply`0x31d100`.
- Separate wrapper`0x30d8c0` calls create then apply. No caller was established for that wrapper in the bounded direct/constructed-pointer scan; no claim of a remote service follows.
- The create function itself uses provider slot+`0x104` when resolving a named composite dependency. This is a native named-resource lifecycle connection, not an external producer.

`verify_composite_dispatch.py` executes36 original ARM type switches (18 values × create/apply). Resource cursor/accessor outputs are fixture inputs; composite apply's type cast explicitly accepts the fixture object. Other apply cases stop at their first type-specific helper. An initial assertion incorrectly expected to pass that cast without modeling it; it failed and was corrected. No successful parse/render claim comes from this bounded test. `verify_composite_caller_chain.py` checks eight branch sites and the exact provider slot. All operate on copied memory, not original image bytes.

The earlier empty caller result remains historical and is explicitly superseded. No numeric upload-order or selector-permutation test was repeated.

## Additional data and exact conditional capture procedures

No new broad vehicle session is required to obtain the default configs or repeat the existing PiP handshake. The following captures are justified only by their specific hypotheses:

| Question | Exact procedure, with vehicle parked | What would resolve it / limitation |
|---|---|---|
| Are packaged broker/QNET defaults the installed configuration? | With the existing approved read-only HU access, read `/etc/servicebroker.cfg` and `/etc/qnet_hosts` twice, retain SHA256/bytes and simultaneous process arguments/mount table. Compare offline to extracted defaults. | Resolves configuration equality and declared routing only; no receiver filesystem proof. Do not request this merely to retrieve already available defaults. |
| Is there a startup-only external producer? | Start the established on-HU passive interface recorder before a normal user-initiated restart. Keep full snap length/both directions, timestamps and drop statistics; retain60seconds after startup. Capture `pidin ar`, `netstat -an`, `ifconfig -a` and existing mount/process-map snapshot. | Can expose runtime endpoint/registration absent in late captures. Laptop ENET alone may not see HU↔receiver traffic; absence on one interface is not universal. |
| Does stock navigation import reach another receiver? | Only if the stock UI supports the import, observe one normal valid route import with full existing passive capture, before/after `/mnt/share/nav` listing and navigation logs. Correlate FBlock52/function0CB3/op6 with actual target/transport. | Establishes runtime navigation target. Even a successful import does not establish named HUD artwork delivery. No malformed packages or guessed commands. |
| Does receiver configuration explain missing VFS? | Only after identifying an existing supported read-only diagnostic for the exact storage/coding field implicated by a trace, collect that export and identity in the same session. | Distinguishes configuration from implementation. No such general receiver filesystem command is established; do not invent one or substitute HU mount output. |

The software input with highest cross-family value is an exact matching G30High3314 or G30Mid3318 application plus its companion assets/OS and version metadata. It is software evidence, not a reason to flash or modify the Supra.

## Reproduction and preservation

New authored tools are under `tools/v3_evidence_audit/`; supporting direct-branch scan uses the already retained `inventory_native_callers.py`. Private evidence roots:

- `outputs/v3-evidence-coverage-2026-12-02/`
- `outputs/v3-cross-firmware-audit-2026-12-02/`
- `outputs/v3-hu-storage-audit-2026-12-02/`
- `outputs/v3-capture-gold-audit-2026-12-02/`

Original firmware, copied historical research, installed software and vehicle state are preserved. Private binaries, PCAPs and OEM config contents are excluded from Git. Presence/indexing is never promoted to full semantic inspection, and no claim that every possible route is exhausted is made.

## Verified saved evidence

Source commit `80bf275e72b9ee41b26b196a801a58f0df2ae33e`. The [private Drive audit archive](https://drive.google.com/file/d/1PKj88ymv9dH_mVdTSgtSU1zHlOwQ9bC0/view) contains74 individually hash-verified files, including the new extracted HU members and native test evidence. Size3,682,675bytes; SHA256 `82445ba8178bfc18d02bfff7a997e75f970893e9f9b781b54b04dc6b2fa0fece`. Drive size/MD5 match the local archive; returned permissions list only the owner. Eight protected original receiver-image hashes remain unchanged. Authored source/reports are on GitHub; private extracted binaries/configs remain out of Git.
