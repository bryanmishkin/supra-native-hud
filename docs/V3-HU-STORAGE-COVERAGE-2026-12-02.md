**3 December targeted follow-up:** [early-capture work](V3-EARLY-CAPTURE-2026-12-03.md) recovered and hash-verified `boot/lib/libnbt_starter_plugin-omap.so` from the already retained expanded boot IFS. The historical FIL-only negative below does not mean the plugin is unavailable.

# Head-unit boot, startup services and private storage evidence audit

## Result

The captured head-unit boot image is now decompressed and its complete image-filesystem directory inspected. It establishes an actual QNX startup chain and concrete configuration files; it does not contain or establish the receiver's Green Hills VFS provider. The private emulator-storage archive is a verified copy of the existing laboratory images, not a previously missed vehicle filesystem dump. No vehicle, original or installed application was changed.

## Executed coverage

| Evidence | Executed examination | Result and remaining boundary |
|---|---|---|
| `outputs/canvas-binding-live-2026-11-19/headunit-firmware/` | Verified all seven manifest sizes and SHA256 values; boot1 and boot2 identical. Expanded boot1's 52 LZO blocks with existing normalizer and local Intel LZO library. Parsed every regular imagefs member (29); individual offsets, sizes and hashes recorded. | Original boot SHA256 `5d4a757bc264861fb48a21fe31a17a6a7b76d2ead598ca37c94e6cfbe2d4db39`; expanded copy SHA256 `1a173f988000a07e59c3789307f6a9688614afb4a4a6d766cf60c4b7d6f96c38`. Original is unchanged. No exact GHS VFS/MaskImage/TestBmp marker in these decompressed members. Lexical absence does not prove interface absence. |
| Boot `.script` and `sysinit` | Extracted privately; inspected startup commands, environment and mount/path strings. | Launches SD driver, sysinit then `/opt/sys/bin/starter` with `libnbt_starter_plugin-omap.so`, `/opt/sys/etc/starter.cfg`. sysinit uses QNX disk partitions and head-unit paths. Native sysinit instructions were not exhaustively traced or run here. |
| `outputs/persistent-offline-2026-11-16/starter-before.cfg` and 19 November captured starter | Parsed all124 process records in each, selected14 relevant filesystem/HMI/broker/network entries and resolved declared interface/environment dependencies. Compared complete configs. | Only observed diff is process17 executable: original `HmiMain3D` vs installed `supra-hmi-start-qnx`. Later capture must not be labeled pristine stock. Service startup entries are unchanged. |
| Captured SOME/IP and DSI configs | Read exact configured files and cross-referenced capture manifests. | SOME/IP maps List, Guidance and DisplaySink to Kombi B00E/B006/B009. DSI file contains two HMIRoadbook aliases; comments explicitly say an entry is needed only if name differs, so this is not a complete registry. |
| `outputs/car-session-return/runtime/` | Hash-pinned string scan of all30 `.so` files. | No exact GHS VFS/MaskImage/TestBmp markers. Generic `Composite` occurs in MoCCA shared library; not treated as receiver serialization proof. Exported interfaces/native caller traces beyond prior work remain separate work. |
| `outputs/Supra-HUD-Native-Text-Private-Emulator-Storage-2026-11-30.zip` | Read manifest and all12 binary payloads; recomputed every SHA256; compared every member to present `hud-full-emulator-008/supra-mid` copy. | All12 match archive manifest AND current laboratory counterparts. This is emulator storage, including generated/adapted configuration, not captured receiver EEPROM/storage. |
| `outputs/hud-emulator-fidelity-2026-11-30/` | Read audit code, audit JSON, active-state scope and current published interpretation; compared private image set as above. | Graphics application bytes match exact008 source. Function processor timing/coding differs; projector data is synthetic; historical setup report is stale. Read-only debugger observation changes timing and is not acceptance of black-box delivery. |

## Concrete startup/service findings

Boot environment selects `/etc/someip/someip.conf`, `/etc/someip/services.conf` and `/etc/dsi/services.conf`. All three are already captured; no need request these again.

- QNET startup process79 requires interface59 (`veom0`), mounts `lsm-qnet.so`, and provides `/proc/mount/net` and `/proc/mount/dev/netmgr`. It identifies the host as hu-omap.nbtevo. This is head-unit QNX networking, not evidence of GHS receiver filesystem service.
- Servicebroker process104 executes `/opt/sys/bin/servicebroker -i1000 -t -f/etc/servicebroker.cfg`, provides `/proc/mount/srv/servicebroker`, and takes trusted-address/reconnect environment. The configuration path is concrete. The cross-firmware audit recovered this default config from existing HU0271A firmware; its local section names the OnOffStarterManager package-administration interfaces. Equality with the installed file is not yet established.
- SOME/IP discovery process111 requires socket, pipe and multicast-route interfaces and uses the captured SOME/IP config. Enhanced testability process112 uses the same config and instance119. Neither startup declaration admits a named TestBmp package.
- Stock HMI process17 uses DSI and MOSTSubSystem, read-only `/opt/hmi/data/ro/`, writable `/var/opt/hmi/data/rw/`, and IBA sources under `/mnt/data/iba`. Those are head-unit asset paths. Receiver namespace ownership/transport is still a separate missing proof.
- Captured `/mnt/share` resolves to the head-unit disk, as earlier mount-table evidence establishes. Boot sysinit strings for AppFS/Apps and coverart do not establish remote receiver mounts.

The recovered boot has no standalone graphics application: it starts the services from disk after sysinit. Thus boot1.ifs alone cannot restore the complete head-unit environment in a paired receiver emulator. It is a different OS/processor environment from the receiver GHS images. Running a QNX VFS service and calling it the receiver's GHS service would be an unsupported substitution.

## Fidelity and missing data with material effect

The private archive provides no missing physical receiver coding/projector/NAND capture: it is byte-for-byte the lab set. Existing exact008 graphics execution is strong evidence for native consumer behavior, but negative service/configuration results retain these limits: function-processor configuration is adapted; projector memory synthetic; board peripherals modeled; prior full.bin includes compatibility changes. No evidence here permits calling the complete emulator byte-identical stock hardware.

Potential captures, after accounting for the now-extracted default configs:

1. Only if an implementation decision depends on installed configuration differing from the extracted HU defaults, collect two read-only reads of `/etc/servicebroker.cfg` and `/etc/qnet_hosts` while parked; record sizes/SHA256 and compare. The default files now exist locally, so merely obtaining their content is not a reason to require the car. Hypothesis: installed routing differs from firmware defaults. This does not itself prove package delivery.
2. For any concrete newly identified broker service, first inspect its captured executable/configuration and supported diagnostic interface offline. Only then capture its existing registration notifications during a normal HU restart and factory navigation activation, using the already validated passive capture infrastructure. Hypothesis: runtime registration supplies transport/ownership absent from alias files. Do not invent an unverified broker-dump command or send generic service requests.
3. If a native service path depends on receiver storage configuration, obtain an existing supported read-only diagnostic export of the exact coding/storage fields implicated by the caller trace. No flash or write. Hypothesis: an emulator-negative result is due to a missing configuration/mount rather than absent stock implementation. A blanket new firmware dump is not justified by this audit.

## Reproduction and private outputs

`tools/v3_evidence_audit/audit_hu_boot_storage.py` accepts expanded boot, storage ZIP and output directory; parses imagefs and verifies archive member hashes. Original compressed image expansion used the existing `work/bimmulator-receiver-review/tools/normalize-qnx-ifs.py` with `/usr/local/bin/python3-intel64` and `IDRIVE_LZO_LIBRARY=/usr/local/lib/liblzo2.dylib`. No dependency was installed.

Artifacts: `boot-files.json`, `original-hu-verification.json`, `private-storage-verification.json`, `archive-current-comparison.json`, `startup-provider-dependencies.json`, `captured-hu-library-scan.json`. Expanded IFS, extracted `.script` and sysinit are private firmware-derived files and must not enter Git. Other inventories contain OEM names and remain private too; publish only authored code and summarized facts.


## Followed new package-administration lead

The parallel archive search found stock HU `servicebroker.cfg` and `qnet_hosts`; see `outputs/v3-cross-firmware-audit-2026-12-02/hu-config-extracted.json`. Defaults list local OnOffStarterManager CommonPackageAdminServer, StarterRegistryServer and TemporaryPackageAdminServer interfaces. QNET lists the OMAP and Jacinto head-unit nodes. These are no longer missing-default-config gaps; installed equality remains unverified.

Executed the newly extracted **stock starterPackageCtrl main instructions** in a bounded ARM emulator, with libc/getopt and QNX open/devctl modeled. Five cases (version/start/stop/requested/current) returned successfully against synthetic package DEMO. This is native client contract verification, not a live server or paired receiver acceptance test.

- Client opens `/dev/starter/version` and `/dev/starter/start`.
- It enumerates existing package records using devctl `0xc0480507`, 72-byte record, then compares the requested package name.
- Start and stop use devctl `0x800c050f` with a 12-byte domain/package/state record; observed states2 and3.
- State queries use `0xc0080508`; version requests use `0x400c0501` and `0x400c0502`.
- The parallel OnOffHuOmapApp trace independently reaches the same devctl record after temporary-package registration checks. Thus the word “package” here denotes registered HU process groups, not receiver bitmap/package bytes. This particular native controller sends neither an artwork filename nor image content.

Stock `starter` executable and client extracted from HU0271A007_095_001 are hash pinned in `starter-extraction.json`. Existing package configuration describes process ownership and dependencies. A complete scan of retained HU SWFL FIL records found starter, starterPackageCtrl, ioamp-starter, starter.cfg and Appstarter.ini; no exact plugin filename `libnbt_starter_plugin-omap.so` FIL record. That does not prove the referenced plugin is absent from all containers or devices. No code was loaded into any physical device or stock receiver process.

New reproducible test: `tools/v3_evidence_audit/verify_starter_package_control.py`. Private artifacts include `starter-package-native-tests.json`, `starterPackageCtrl-main.json`, `all-starter-records.json`. Firmware-derived binaries and disassembly remain private.
