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

## OS callback writer and escaped-pointer follow-up

`inventory_os_callback_refs.py` examines all16 decoded non-flash segments for callback/base literal pointers and nearby ARM/Thumb MOVW/MOVT constructions of addresses0x40b03d00..0x40b03e04. Five nearby constructions are identified. Only dispatcher read0x40800bb6 and initializer write0x4080105a concern the callback or base. The other three refer to neighboring globals0x40b03df9,0x40b03dfd and0x40b03de0. No literal callback/base pointer is found. This is a bounded constant-reference search, **not complete alias analysis**; computed addresses, indirect stores and later configurations remain outside its proof.

The initializer does pass base0x40b03e00 to the ResourceManager constructor, so absence of another direct constant was not enough. `verify_os_manager_context.py` follows that concrete escape through native execution. Constructor0x40800dfa stores the base at `manager+0x1c`; native allocation/free routines0x408000b0/0x408000f8 use it as the heap-usage counter. Four cases (1,16,64 and53856 requested bytes) increment the counter by requested size+4 and return it to zero after free. The adjacent callback at0x40b03e04 remains0x40800df7 throughout. A memory-write watch observes exactly one callback write: native default initialization at0x4080105a.

The constructor executes up to0x40800f88, before OS task creation. Backing heap allocation/free are modeled; native size checks, pool initialization and accounting execute. Required adjacent OS segments are mapped and their hashes recorded. This confirms that the known escaped base pointer is a heap-accounting argument, not a demonstrated late callback-installation API. It does not prove no other alias can replace the callback. No head-unit admission, volatile module loader, scene binding or automatic factory-warning coexistence follows from this experiment.

Reports: `os-callback-constant-refs.json` and `os-manager-context.json` under `outputs/v3-nonflash-extension-2026-12-02`.

## CcCollection binding consumer

The image bind at0x232de8 belongs to loader0x232d7c. Its native caller reads the widget provider at object+0x10, calls the provider's named lookup slot+0x6c with the fourth function argument, then release slot+0x74 before constructing the wrapper. It does not perform a numeric RIC lookup at that boundary.

`verify_cc_collection_names.py` executes the concrete caller0x2312e8 twice, pre-seeding the image-name fields with numeric resource IDs0x01000008/09. Native initialization overwrites those fields and requests the same ten fixed `Imports#ki#ki_CcCollection#...` asset names: car, hood, left door, right door and tailgate, each with left/right views. Five indexes per side are observed. Image-loader calls are observed at the boundary; no GPU load is claimed. Native base-array initialization executes; logging, node lookup/conversion and final virtual callback are modeled.

Event registration code0x232b22 selects internal events1 and0x151. Handler0x232b56 sends0x151 to0x232be2, which reads eight16-bit check-control identities and updates five visibility flags. The verifier executes the mapper0x232c28 on3003 inputs (0..2999 plus two numeric RIC IDs and0xffffffff); only14,15,18,19 and811 set a flag. Six complete native0x151 handler cases execute with the stock provider function table0x688f38. Primaries14/15/18/19 admit the supplied additional warning identities, while0 and811 do not in these cases. All cases set the dirty byte; none calls the image loader. The stock provider pointer is initialized synthetically; no parser or message classifier is substituted.

This candidate controls the visibility of fixed car-part graphics, not the content of an uploaded numeric image. The identified asset namespace is `ki`; this fixture does not establish windshield routing. Bounds proved here are five indexed image parts per side and eight warning identities per event—not widget pixel dimensions or a408×132 surface. Native internal event IDs are not wire commands. No external admission, factory-warning coexistence or custom-artwork deployment follows. Reports: `cc-collection-names.json` and bounded `cc-collection-callers.json` in the private nonflash evidence directory.

## Remaining direct image-bind candidates

The NaviComingRoad bind0x267f18 is inside DrawRoadIcons0x267e36; it takes caller-supplied RLE pixels through decoder0x2d4860. Function pointers0x267e37 occur in the base and HUD vtables (including HUD table0x5cce34, slot0x8c at0x5ccec0). This reconnects to the already established V1 B006 road-icon route, not an unexplored full-area route. Existing normally booted scene evidence in the acceptance report measures both NaviComingRoadHud layouts230×36, with advertised individual icon bounds150×36. Those values are previous observed evidence, not remeasured in this experiment.

Of the remaining binding callers,0x213794 belongs to a `FadingMask` creation path.0x35bba4 is in `Candera::Internal::BitmapTextBrushCache`, identified by the native vtable/RTTI at0xadf7e4/0xadf82c; it allocates a one-byte-per-pixel backing buffer for text rendering. Neither call site by itself provides custom bitmap admission.

The remaining generic helper0x306b98 is different enough to execute: it calls native provider getter0x2eb32c, named bitmap lookup slot+0x6c, and then image bind0x365b48 with release callback0x306b94. `verify_generic_named_image_helper.py` executes that helper against two original408×132 packages, including native registration, name lookup, decompression and bitmap construction. Both runs deliver exact custom pixels to the binding boundary; cache eviction and owned package removal make the same helper return false without invoking binding. Image bind itself is intercepted and returns success, so this is **not GPU rendering or external binding proof**. The provider/manager and input package are synthetic; OS support is modeled.

The bounded direct-branch scanner finds no immediate caller for generic helper0x306b98, and no literal function pointer was found in the main image. This does not exclude indirect/computed or cross-image callers. It exposes another internal named-image helper but supplies no admitted head-unit operation. Reports: `generic-named-image-helper.json` and `remaining-binder-callers.json` in the private nonflash evidence directory.

## Boot-module walker versus a volatile application loader

The actual code associated with “Initializing boot modules” is0x408cf14a. It traverses a fixed null-terminated table at0x408e635c. `verify_os_boot_module_walk.py` executes its native dependency traversal/state transitions against the recovered table. Ten module initializer boundaries are reached in dependency order: Resource Manager, Flash IO, System Resources, SD/MMC IO, RawNAND, GALcore, TCP/IP, OSA Helper, I/O termination setup and late kernel clear. These are linked initializer function pointers; this walker does not consume an ELF file/path or a head-unit resource ID.

Hardware/OS initializer bodies and output routines are observed at their boundaries and return modeled success. An external dependency list at0x4104a358 is empty in the fixture; no fallback resolver calls occur. Therefore this is not an actual OS boot, ELF loader test or service-registration success. The important concrete connection is Resource Manager descriptor0x408e63a0 → initializer0x40801047, the callback initializer tested above. It does not introduce a separate runtime extension admission mechanism.

A bounded native immediate-branch scan finds caller0x408b6040 in startup initialization, following board/device initialization calls0x4080ca10 and0x408afc36. No additional immediate caller is found in this OS segment. Computed/indirect callers and other address spaces are not excluded. The separate “ELF Loader Time” text remains a boot timing label; no actual ELF parser or live loader service has been established from it. A proven VFS client likewise establishes file access, not an admitted remote program-loader service.

Reports: `os-boot-module-walk.json` and `os-module-callers.json`. No legitimate volatile application delivery contract is established by these paths. A concrete admitted loader/service interface, including ownership and execution permissions, remains required before proposing a no-flash receiver-side component. No bypass or physical receiver action was attempted.
