# Cross-firmware and Toyota archive coverage

The available Toyota archive does not contain the G30 High/Mid or Rolls-Royce graphics images identified by the related-framework research. The existing 004 receiver supplies a useful control: twelve common runtime sections are byte-identical to 008, including the complete kernel and secondary application. Replacing those components with their 004 counterparts would not add a different filesystem provider.

## Executed checks

A fresh technical listing of the local `Toyota S18T_PSdZData 4.51.24 Full.7z` was compared to the retained listing. All 3,598 entry paths match in order. The archive is 7,816,282,066 bytes. Its previously recorded SHA-256 is `13945b42c82edd4f42b46bb2d76f7307758d2b44b08e88783be3efe19508d0e7`; this pass regenerated the listing, not that archive-wide hash.

There are 915 `.bin.` entries. The original full-archive extraction directory contains 221 listed entries, of which four are binary SWFLs. This is **not** a count of everything extracted elsewhere: for example, the HU `00002720` binary is retained separately under the head-unit resources investigation. An archive listing is not content inspection of all 915 binaries.

The marker/hash scan read 65 files: sixteen retained 004 runtime files and forty-nine 008 decoded/flash files. These are not 65 distinct executable components; the 008 set includes both flash representations and nested runtime images. Exact markers covered VFS connection, TestBmp, MaskImage, Composite, filesystem-client initialization, SD device naming, package and framework identification. Private output records all file hashes and offsets. Marker presence does not establish a registered provider or wire accessibility.

Fifteen runtime filenames overlap between 004 and 008. Twelve are byte-identical: kernel `40800000`, its seven associated RO/configuration sections, secondary `49490000`, and `494c0000`, `49510000`, `49560000`. The changed common sections are `4948b000`, `4948dfc0` and main application `49800000`. The 004 `4a440000` section has no same-name counterpart in this comparison.

Native comparisons disassembled the original main-application acquisition (`0x1d642`), page setup (`0x1d1fa`) and client initialization (`0x1da34`) prefixes in both versions. Each first 96-byte window has the same instruction mnemonic sequence; operand differences include relocated global pointers and the OS lookup call (`0x3a315c` in 004, `0x3a498c` in 008). This is a bounded client similarity result, not whole-function semantic equivalence or proof that every provider is absent. The service-manager initialization and add routine have unique matching 24-byte prefix candidates in 004 at `0x15c3b0` and `0x175084` respectively, versus `0x15c858` and `0x17552c` in 008. Prefixes alone are candidate mappings, not independently verified service registries.

## Related implementations inspected

The locally retained HMIEmu family documentation and associated setup/input source were inspected. These are research/source evidence, **not newly executed BMW firmware**.

| Family | Framework evidence | Relevant native path | Binary coverage in local Toyota archive |
|---|---|---|---|
| Supra Mid | Candera 2.9.5, HMI 5.2.6 | TestBmp named provider; B006 resources; current exact008 research | 5FFB–5FFE 008 present; decoded and tested |
| BMW G30 High | Candera 2.9.5, HMI 4.11.10; INTEGRITY/i.MX6/Vivante | B006 high-guidance resource → IPU capture → B009 DisplaySink completion → frame plane/counter selection; factory dynamic video consumer | 3313–3316 not present in listing; no matching local workspace image located |
| BMW G30 Mid | Candera/INTEGRITY/i.MX6; same board family | B006/B009 and IPU video; NAND VP8 welcome resources | 3317–331B not present in listing; no matching local workspace image located |
| Rolls-Royce IC_RR-BO | Candera 2.9.5, HMI 5.6.6; sixteen-section NOR boot | Similar NOR/NAND ownership and startup; one NAND asset library instead of G30 High's five | 51D6–51D9 not present in listing |
| MINI digital | Candera/INTEGRITY11.4.4 | NAND VP8 clips through VPUIODevice; source explicitly reports no SOME/IP interface | Research is not an interchangeable receiver admission mechanism |

The G30 High reference identifies native capture start `0x1b4dbc → 0x10e7ea`, capture task `0x10ee34`, frame metadata consumer `0x42ad06`, and ownership transition through B009 notification `0x8001`/completion `0x0001`. The documented resource is a video input, not a named Candera package. This distinguishes a demonstrated external dynamic consumer architecture from the still-missing TestBmp package admission. Copying its addresses or assuming Supra equivalence would be invalid; the current Supra PiP work must establish the matching path separately.

The related source describes persistent storage preparation and ENBD asset ownership, not an exposed host-write filesystem. Filesystem image construction by an emulator setup tool must not be relabeled external stock service admission.

## Coverage and material gaps

| Evidence | Actually inspected now | Still unexamined / unavailable | Data that materially changes the next test |
|---|---|---|---|
| Full Toyota archive | Fresh complete directory listing, receiver inventory, extracted coverage | Most unrelated binary payload contents remain unexamined; they are not presumed relevant graphics providers | Resolve package role from ECU/KIS references before extracting unrelated payloads |
| Receiver004 vs008 | Every retained runtime section hashed; client prefixes disassembled; markers scanned | Full relocated main-app service and asset lifecycle equivalence not proved | No reason to repeat identical kernel/secondary service searches as a different implementation |
| Related BMW families | Native addresses, startup/storage and video consumer research/source | Matching G303314/3318 and RR51D7 binaries are not in this Toyota archive or located workspace set | Exact G303314 005_010_007 / G30Mid3318 005_012_xxx plus companion assets would permit actual caller/service diffing |
| HU delivery | Located independently retained HU02720 and original starter/DSI captures; passed exact paths to boot audit | Content inspection belongs to coordinated head-unit audit | Existing starter.cfg and DSI capture eliminate a need to request them from the car |

No new vehicle capture is justified merely to repeat kernel or client code comparison. For the related BMW binary comparison the missing input is software data, not a Supra capture. Any physical PiP transport capture belongs to the separate evidence-backed PiP procedure, not this archive audit.

Private evidence: `outputs/v3-cross-firmware-audit-2026-12-02/` (`archive-list-fresh.txt`, `inventory.json`, `runtime-equivalence.json`, `native-comparison.json`). Reproducible tools: `tools/v3_evidence_audit/cross_firmware_inventory.py` and `compare_native_prefixes.py`. All checks are read-only against originals; no vehicle operation, firmware modification or installed V1/V2 change occurred.

## Executed follow-up: missing broker and host configuration recovered

The proposed broker/host configuration capture is no longer needed to obtain the archive defaults. A raw-name scan of all eleven retained HU SWFL payloads located both real FIL members in `swfl_0000271a.bin.007_095_001`. The extracted `servicebroker.cfg` is 379 bytes (SHA-256 `968bb80c541fa0f25d19a23ce1549ea7dafe0fc28bf361317c0cb243f39b5bfd`); `qnet_hosts` is 121 bytes (`f95299cabd89ec60ff066549527a1210b1a56d38f535a64c5d7765f5c97156ba`). The current installed copies have not been compared with these archive defaults.

Broker local registrations include `OnOffStarterManager.DSYSOnOffTemporaryPackageAdminServer`, its CommonPackageAdmin and StarterRegistry companions, persistency and system-management services. QNET lists the head-unit OMAP and Jacinto nodes, not a receiver named-resource host. Configuration membership alone does not prove an asset admission service.

The new package-administration lead was followed into actual executable ownership rather than left at a name. The archive's `OnOffHuOmapApp` contains the server stub and admin handler; `NBTCarHU`, `ConnStarter` and media components contain client references. The private extraction manifest records sizes, offsets and hashes. `OnOffHuOmapApp` SHA-256 is `8761d0e00068a55121ece9c872e02ffb84fe98099b3fd7941342ff788a645f7a`.

ARM disassembly identifies the temporary-admin handler at `0x1340b4`. It looks up an existing domain/package object through `0x135a18` and branches to errors for nonexistent packages, disallowed temporary administration or an existing conflicting admin. This is authorization to control a registered starter package, not acceptance of an arbitrary uploaded asset package.

The native registry's request-state operation at `0x135380` constructs a 12-byte domain/package/state record and calls the actual imported `CHBIODevice::devctl` through PLT `0x11ba8c`, command `0x800c050f`, timeout 1000. Import identity was resolved through the ELF relocation at GOT `0x26cf9c`. No image buffer, filename or Candera resource identifier is carried by this operation. Static disassembly alone is not a live service test; the coordinated HU audit independently executed the original `starterPackageCtrl` client against modeled QNX boundaries and confirmed the same command/layout for start and stop, using only a synthetic registered package. Its endpoint is `/dev/starter/start`; it enumerates already registered package names. Together these establish HU process/package lifecycle semantics, not receiver named-asset admission or a general application uploader.

Private follow-up files: `hu-config-name-scan.json`, `hu-config-extracted.json`, `package-admin-extraction.json`, `package-admin-owners.json`, `package-admin-native.json`, the two extracted configs and three extracted executables. Extracted OEM files remain private. Generic extraction source is `tools/v3_evidence_audit/extract_hu_fil.py`. All originals remain unchanged.
