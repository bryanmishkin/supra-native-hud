# Receiver boot and download admission — 4 December

Saved: [verified GitHub and private Drive recovery](V3-BOOT-ADMISSION-BACKUP-2026-12-04.md).

**The recovered factory boot/download path does not provide the demonstrated dashboard with a RAM-only activation route.** Original boot-manager code loads images from configured NOR locations. The recovered graphics bootloader's native programming-address checks reject the kernel and application RAM addresses, and its inter-processor request handler returns the original rejection. No modified application was admitted or booted through this interface.

This answers the concrete next lead after the [initialized-service/loader comparison](V3-NONFLASH-ACTIVATION-2026-12-04.md). It does not establish universal absence of undocumented vendor functionality. The working [externally driven dashboard](HUD-EXTERNAL-DASHBOARD-2026-12-04.md) remains an explicitly modified-emulator application. Physical activation is still unmet. No car connection, deployment, startup changes, physical writes, flashing, access-check bypass or paired-emulator modification occurred in this follow-up. V1/V2, the installation kit and V4 are unchanged.

## Exact retained inputs

The saved [receiver identity](RECEIVER-IDENTITY-RESULT-2026-11-19.md) reports BTLD `00005ab0.007_001_001` and FLSL `00005ffa.007_001_001`, alongside SWFL008. Six members (bin/XML/BSW for both components), totaling 1,743,521 bytes, were selectively extracted from the already retained Toyota S18T PSdZData4.51.24 archive. All six lengths and CRCs match its original listing; all payloads have SHA256 identities. No new firmware download or full-archive extraction.

| Input | SHA256 |
| --- | --- |
| BTLD binary | `3d8dd97c543489aa01fa861210a2dce8e8fecc7c52d12803829b0c54e8556f00` |
| FLSL binary | `16ec36f20435f2bb900e4ee5c5467e6c7f56e52ce41d68d4649c3bf7b938f08f` |
| Decoded FLSL main segment | `f04069a880928cf10065aa25e109e126e53518e7ca958920dac6fc3104c6adf2` |
| Original boot manager | `ff4615bbf90730bac5a9f0422668204a20645f26cd5a08a76343300b725b89e9` |
| Recovered GP bootloader kernel section | `fb64a8cad28ecb8ebe3091e491d51344ee1ae137d31a1a0616319505e24e2340` |

These are **version-matched package identities**, not a fresh hash match to installed vehicle binaries. Package XML advertises signed RSA1536/SHA256 containers; this work does not claim to have executed their complete signature-verification path.

Strict NRV extraction produces24 segments. The FLSL is a BootLoaderUpdater image containing the actual GP bootloader at main-segment offset `0x300000` and the boot manager at `0x600000`. Its original updater table supplies source/destination chunk pairs: GP image `DC880000` → `DC020000`, boot manager `DCB80000` → `DC000000`. Native updater callbacks perform erase/copy/verify operations. Those programming operations were inspected statically and **not executed**.

## Original boot-manager execution

The embedded NXP vector/boot-data records establish load base `0x00907000`, entry `0x00909000`, extent `0x1030c`. Original configuration getters `0x0090cd20` and `0x0090cd38` return NOR offsets `0x20000` and `0x580000`. Original callers select these getters before reader `0x0090b1a8` / wrapper `0x0090b4c8`.

The bounded CPU fixture executes original header parsing, section sorting, copying, LZ4 decompression, address normalization and handoff setup. It models UART, deterministic timer, secondary-worker management, cache/MMU maintenance and board shutdown. Secondary-worker status is inert; the original local fallback does the copying. The input NOR mapping is read-only. Execution stops **before** `bx r4` at `0x0090b5ac`; this is not a complete kernel boot, physical boot or external custom-image admission.

Six cases pass:

- Both original configuration getters return their exact fixed offsets.
- All eight GP bootloader sections loaded from the updater's destination layout match the independently decoded originals byte-for-byte.
- The original FLSL legacy NANDboot body copies exactly (1,419,852 bytes).
- All16 normal Supra008 application sections match the retained decoded originals byte-for-byte.
- A damaged-magic synthetic control returns `FFFFFFFF` from the reader without calling either copy/decompression wrapper.

The source is fixed NOR, even though execution subsequently occurs in RAM. This is not a mechanism for externally supplying a new RAM application.

## Native download admission and actual receiving callback

The FP diagnostic table binds service34 to `0x011bb14c`, with download callback `0x011e6e1e`. Its fallback prepares an inter-processor F1/method2 request through `0x011986c6`. The corresponding GP image is now available, so the investigation does not end at that outgoing boundary.

The GP dispatch descriptor at `0x409495d8` identifies F1 with six methods and table `0x40949650`. Method2 binds `0x40825f4a`. Separately, the GP diagnostic service34 binds `0x4083ad1a`; its original callback table at `0x40950560` selects download `0x40834b48`, transfer `0x408363c6` and exit `0x40834e48`.

The original receiving chain is:

`method2 callback 40825f4a → request parser 4082600a → download 40834b48 → predicate 40834a18 → range/ownership check 40834a64 → configured-address lookup 4083fdf8`.

The original lookup uses count getter `0x4083fc20` and table `0x409520d4`. Its complete six configured programming ranges are:

| Start | End, exclusive | Sector size | Count |
| --- | --- | --- | --- |
| `D9820000` | `DC000000` | `160000` | 29 |
| `DC020000` | `DC320000` | `60000` | 8 |
| `DC320000` | `DC380000` | `20000` | 3 |
| `DC500000` | `DC580000` | `20000` | 4 |
| `DC580000` | `DDFA0000` | `160000` | 19 |
| `DDFA0000` | `DE000000` | `20000` | 3 |

All12 first/last-byte controls resolve through original instructions. Four relevant physical/virtual RAM addresses (`10800000`, `19800000`, `40800000`, `49800000`) and two outer-boundary controls do not. All four aligned4096-byte RAM requests return `0x31` through the original download predicate.

Four additional synthetic method2 request cases execute the receiving parser and download path. The native role-setting receive routine first consumes a disclosed synthetic status; its original setter establishes receiver role. The download parser itself reads program state4 from the synthetic request. The harness does not write program state directly, relax admission, substitute resource owners or create an erased-state table. Native checks reject each RAM address and construct reply `01 31 00 00 00 00` at the outbound message boundary. Fallback `0x408318aa` also runs and returns failure in receiver role.

Only logging, post-role message forwarding and outbound message delivery are modeled for those four cases. The original request parser, checks, role getter/setter and response construction execute. Code/constant input pages are read-only; no physical or emulated flash-writing region is mapped. No successful transport handshake, authenticated vehicle session or positive programming authorization is claimed. These are synthetic rejection fixtures, not captured traffic and not an externally delivered boot.

**26 admission cases pass:**18 configured-range controls, four original RAM predicates, and four receiving-callback rejections. The complete table explains this path's exclusion; four example addresses alone are not presented as exhaustive proof about all receiver interfaces.

## Corrections and retained failures

Initial disassembly used an incorrect boot-manager base before the NXP vector established `00907000`; preliminary FP contexts also used flash offsets before the native relocation records established their runtime relationship. Those exploratory files remain private and are superseded by the named native traces and successful fixtures. No successful native result relies on the preliminary mappings.

The older generic NORboot unpacker interpreted header `+0x0c` as the first-record offset. It is the **section count** in this boot manager: records start at `+0x10`. The error was invisible for a16-section application and yielded no sections for this eight-section bootloader. The corrected bounded decoder follows the original instructions and all eight outputs now match native decompression. Earlier `decoded`/`decoded-b` results and logs are retained; `decoded-c` is authoritative. Empty decoder output is not evidence that the package lacks a bootloader.

## Decision and physical requirements

The retained bootloader lead is closed for the tested **diagnostic programming / fixed-NOR boot** path. It cannot activate the demonstrated RAM-resident V3 modification under the no-flashing requirement. No new deployable package or vehicle test is justified by this result. The paired renderer did not need another benchmark to establish this limitation.

Physical activation still requires a receiver-matched, permitted mechanism to admit/start the additional code and integrate the [11 demonstrated application changes and lifecycle access](HUD-DASHBOARD-CONTENTION-2026-12-04.md#actual-modifications-and-physical-activation-requirements): upload/removal callbacks, writable owned state, graphics-task context, inactive consumer replacement, warning handoff and cleanup/unload. Neither HU QNX installation nor loading original code from NOR supplies that mechanism. A vendor-supported volatile loader/extension with this integration contract would materially change the decision; none is established in the retained evidence. This is a specific missing prerequisite, not a claim that flashing automatically solves deployment or that every imaginable route is impossible.

No independently justified new Supra activation candidate emerged from this bounded work. The current full-area implementation remains software research, while the separately prepared V2 installation candidate is unaffected.

## Reproduction and preservation

See [tool commands and fixture boundaries](../tools/v3_activation_20261204/README.md#boot-and-programming-admission-follow-up). Private root: `outputs/v3-receiver-boot-admission-2026-12-04/`. Authoritative artifacts: `decoded-c/report.json`, `native-b/report.json`, `admission-a/report.json`; original archive listing, six exact package members, static caller evidence, initial failed/misinterpreted outputs and input identities are retained. Original source files are verified unchanged. No firmware, private tables or generated target binaries are included in Git.
