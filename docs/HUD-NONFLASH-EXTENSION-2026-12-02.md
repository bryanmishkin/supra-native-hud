# Non-flashing extension candidates — 2 December 2026

V3 deployment must preserve the physical receiver firmware. Emulator-only modified application experiments are research references, not a deployment contract. This investigation makes no vehicle connection and changes no V1/V2 application or firmware input.

## DLT file plugin candidate: native execution establishes export direction

A previously unclassified exact008 string at0x2de0f4 says “Application for the file plugin”;0x2de118 says “File Transfer Context”. They belong to `Service.DiagnosticLogAndTrace`, not a demonstrated Candera extension loader. Initializer0x2ddeb0 registers application `SYS` and context `FILE`. The nearby records include `FLIF`, `FLST`, `FLDA` and `FLFI`.

`tools/emulator_picture_selection_008/nonflash-extension/verify_dlt_file_direction.py` executes the native data-chunk function0x2ded30 with64,1980,1981 and4096 source bytes. The actual chunk-count arithmetic, bounded chunk loop and memory copies execute. Seven emitted `FLDA` records reconstruct the four caller-supplied inputs exactly. Each chunk copies **from the caller's memory into DLT's outgoing buffer0xd122c4**. No watched package registration, asset-list setter, named bitmap lookup or file-stream constructor executes.

Logging delivery, available transmission credit, checksum and delay are explicit support substitutions; no network transport or actual file I/O is claimed. This establishes the direction of the identified routine. It does not prove every DLT control operation incapable of other behavior, but the file-plugin name is not evidence of an inbound artwork loader or application extension endpoint. No guessed packet was sent.

Private native report: `outputs/v3-nonflash-extension-2026-12-02/dlt-file-direction.json`. The exact008 main-image hash is enforced.

## Native operation callers

`inventory_native_callers.py` scans immediate ARM and Thumb branch encodings over virtual0x10000–0x440000 and independently validates each candidate instruction with Capstone. It does **not** establish all indirect callers or function membership; embedded data can decode as instructions. The report records this limitation per candidate and preserves nearby decoded context.

The package registration facade0x2e111c obtains the global manager then tail-calls0x2e5bf8. Its three immediate caller candidates are0x1ac424,0x1ac48e and0x1ac4aa. The latter two match the earlier normal-boot registration return sites. The paired removal facade0x2e1144 tail-calls0x2e5c88 and has candidate0x1ac38c. Thus this additional facade reconnects to the existing asset dispatcher rather than identifying a new network entry.

The image-binding operation0x365b48 has ten direct-branch candidates. Context identifies existing consumers including TestBmp0x298244, list bitmap0x257d1a, NaviComingRoad0x267f18, CcCollection0x232de8 and CbsReset0x225a9e. Render invalidation0x19fcfc has45 immediate candidates spread across widget update routines. No immediate call to GPUcreate0x365bd0 or GPUrelease0x365ce0 appears in the scanned prefix; virtual dispatch and other regions are not excluded.

These shared operations explain why working small-widget consumers and TestBmp use the same graphics machinery. Shared native rendering primitives do not mean a head-unit application can directly call them across the receiver boundary. An external source/consumer selection contract is still required. The initialized asset-list producer and existing file/memory/stream adapters remain the previously documented local startup mechanisms; this pass finds no new admitted head-unit API.

Private caller report: `outputs/v3-nonflash-extension-2026-12-02/native-operation-callers.json`. Neither report claims all non-flashing avenues exhausted.

## Receiver OS ResourceManager candidate

The separate exact008 OS segment `5ffc-40800000.bin` contains an actual command dispatcher, not merely a plugin string. Native execution of `0x40800a86` confirms selection of `procure`, `register`, `reglink`, `delete`, and `procure-delete` operations. The registration leaf is `0x4080098c`; its `reglink` boolean is 0 for register and 1 for reglink. Its parser subsequently requires `name=` and optional `passwd=` fields. This is the OS ResourceManager namespace, distinct from Candera package registration at `0x2e5bf8`.

`verify_os_resource_dispatch.py` executes the native prefix comparisons against eight local message descriptors. Leaf operations are intercepted for observation; no resource is registered. The native initializer prefix at `0x40801046..0x4080105c` writes default callback `0x40800df7` to pointer `0x40b03e04`; the verifier executes that prefix without substitution. Three nonmatching local controls then execute the real default callback and return `0x85`. This excludes a generic loader through that default callback, but does not exclude later callback replacement by another component. The server loop at `0x40800c80` consumes object/message descriptors through OS service wrappers; the observed calls do not establish a network transport or head-unit access.

The OS segment also contains an “ELF Loader Time” boot measurement string at `0x4080c26c` and “Initializing boot modules” at `0x408cf38c`. These are boot evidence, not runtime installation admission. No module-loading endpoint follows from them. The next unresolved boundary is any later replacement of the default callback and any admitted network-to-object producer. Exact008 OS SHA256: `39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4`. Report: `outputs/v3-nonflash-extension-2026-12-02/os-resource-dispatch.json`.

The OS `HandleRemoteRequest callback` label at `0x408c3a28` sits among task scheduling, queued message and interrupt callback labels. Nearby native execution paths use a processor-indexed table at `0x40b01358`, exclusive atomic operations and interrupt helper `0x408060a8`. This makes the label insufficient evidence of Ethernet RPC; it must not be presented as an externally invocable renderer service. This observation is static and does not characterize every caller of the callback.

## Resource replacement versus retained decoded pixels

`verify_retained_resource_pixels.py` closes a narrower lifetime question with native execution. It uploads A through the actual RIC upload handler into a synthetic admitted Guidance service, resolves its numeric registry entry and decodes its RLE using native `0x2d4860`. That decoded allocation is retained. Eight same-ID alternating B/A uploads all replace the registry bytes exactly; none writes the retained A allocation or enters watched named registration/lookup, image bind/create/release or render invalidation functions. Explicit native re-decoding after every replacement produces the newly uploaded pixels in a distinct allocation. Owned resource removal succeeds and the retained allocation still contains A.

This proves the upload handler does not automatically mutate an already decoded image buffer in this fixture. It does **not** instantiate a shared GPU wrapper, subscribe a widget or execute downstream scene notifications. Pixel allocation and OS/logging support are modeled. It therefore cannot alone exclude a consumer refresh callback, and must not be promoted to a proof that one-time TestBmp binding is sufficient or insufficient for every external refresh path.

The actual list image-building caller at `0x257cc0` creates a wrapper through `0x365af4`, builds its image through `0x257e88`, binds through `0x365b48`, and attaches through `0x257d62`. This static sequence supports investigating consumer rebuild/reattachment, rather than assuming registry replacement mutates a previously bound GPU image. Existing held-focus list tests already demonstrate model-driven external refresh; the corresponding stock TestBmp subscription remains unidentified. Report: `outputs/v3-nonflash-extension-2026-12-02/retained-resource-pixels.json`.
