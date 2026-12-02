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

## CBS reset image producer (native execution)

`verify_cbs_reset_producer.py` executes the exact stock initializer `0x2d2108`,
which installs CBS provider table `0x688e14` at `0x25c5b88`. This is a different
provider from check-control table `0x688f38` at `0x25c5b8c`.

The CBS model producer starts at `0x2c8d20`. It retrieves internal model `0x4d`
at `0x2c8d46` through `0x191184` into stack+0x48. At `0x2c8d78..7e`, the first
byte becomes the selector at stack+0x24. The tested native segment
`0x2c8f9a..0x2c8fa8` calls wrapper `0x2d217c`, which dispatches CBS slot+0xc to
`0x2def12`, and publishes the returned pointer as internal event `0x15e`.
The getter resolves a selector through `0x2dee84`, bounds the result to fourteen
records, and takes a pointer from a compiled twelve-byte record table. It does
not treat the selector as an uploaded bitmap ID or an address.

All 256 byte selectors plus numeric RIC IDs `0x01000008`, `0x01000009`, and
`0xffffffff` were executed (259 cases). Fourteen selectors produced non-null
compiled descriptors, all **64×64**. The other selectors, including those RIC
IDs, returned null. The fixture then separately invoked actual consumer
`0x225822` with the published pointer: every case stored exactly that pointer
at widget+0x2c and set dirty bit1. Publication itself is intercepted; the full
event dispatcher and full model producer are not emulated here. No screenshot,
rendering, external packet admission, or arbitrary-pointer binding is claimed.

The consumer's raw descriptor contract is real, but this traced producer only
supplies compiled CBS icons. The producer's input is a byte-sized service
selector. An external writer for model `0x4d` could select those stock icons;
that alone would not supply arbitrary pixels. An alternate producer or an
independently admitted resource registration remains necessary for custom
images. The separate startup event publication around `0x1524de` has not been
classified by this fixture; this is a bounded finding, not exclusion of every
possible producer.

Reproduce from repository root:

```sh
../analysis-venv/bin/python tools/emulator_picture_selection_008/nonflash-extension/verify_cbs_reset_producer.py --image ../../outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin --output ../../outputs/v3-nonflash-extension-2026-12-02/cbs-reset-producer.json
```

Follow-up closes that particular alternate-publication ambiguity: actual native
mapping routine `0x3fdc66` maps external enum `0x15e` to **internal event `0x6b`**.
The sequence at `0x1524de` places the mapped value in r1 before publication;
it therefore is not another producer of internal CBS event `0x15e`.
This mapping execution is included in the same fixture/report.

## Pending reload ownership, native attach/remove fixture

The RTTI at `0x4850b4` is connected to dynamic-property metadata `0x4850a4`,
table `0x484bb4`, and lazy-initialized property key `0xd38dbc`. Numerous references
are copies of this same initialization sequence, not distinct service registrations.

Actual operations located:

- `0x2e4ce4`: attach a local ReloadEntry pointer to a consumer using property
  setter `0x121630`; walk its dependency list and increment pending counters.
- `0x2e4da4`: remove the property with `0x122200`; walk dependencies and decrement
  counters. Counter reaching zero takes a distinct completion branch.
- `0x3321b4`: retrieves the property with `0x121420` and adds a dependent object.
- Image-specific constructor `0x306aa0` allocates a 32-byte entry, copies a name,
  assigns the existing named-image callback `0x306b98` at entry+0x18, attaches
  ownership with `0x2e4ce4`, and queues the entry on a locked local list.
- Its immediate caller is native factory `0x2ed2c0` (callsite `0x2ed330`). This
  is an actual named-image reload path, not proof of a head-unit wire command.

`verify_reload_property.py` executes native attach/read/remove successfully on
an empty local consumer with a synthetic local entry and empty dependency list.
The key uses the exact layout initialized by `0x2e536c..0x2e538c`. Readback changes
from the entry pointer to zero after removal. Native property routines execute;
there is no intercepted substitute for property assignment. This narrowly
establishes ownership mechanics, **not** external admission, pixel updates,
nonempty dependency completion, GPU redraw or factory arbitration.

The bounded immediate-caller scan finds four attach and four detach callers;
reports are `reload-callers.json` and `reload-constructor-callers.json` in the
private output directory. The constructor's copied asset name and existing
callback link this path to named asset resolution. No admitted external producer
of that name/context has yet been demonstrated. The concrete remaining boundary
is whether an externally admitted resource operation can instantiate/update this
native name/context and its owned provider; direct local property insertion does
not answer it. This evidence does not restrict reload to boot, nor establish a
numeric RIC-to-named-provider bridge.

```sh
../analysis-venv/bin/python tools/emulator_picture_selection_008/nonflash-extension/verify_reload_property.py --image ../../outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin --output ../../outputs/v3-nonflash-extension-2026-12-02/reload-property.json
```

### Reload queue execution and producer boundary

`verify_reload_dispatch.py` now executes the actual wrapper constructor
`0x365af4`, image reload constructor `0x306aa0`, queue step `0x2e48c0`, virtual
reload dispatcher `0x2e4a80`, callback `0x306a18`, and named-image helper
`0x306b98`. Before package registration the step returns 2 and retains the
pending entry. Registering the native package does not synchronously bind it;
the next queue step decodes the exact custom 408×132 pixels, reaches the binder,
removes ownership, returns 0, and empties all three queue links. Replacing the
package after success does not requeue the completed entry in this fixture.
GPU binding is intercepted; time-token support `0x10f1f8/0x10f1a0` is modeled.
No complete scene or downstream observer graph is present, so the replacement
result is confined to this local queue fixture.

The previously unknown indirect caller of `0x306b98` is now demonstrated:
entry+0x18 contains that function, `0x306a18` calls it, and the entry's actual
vtable at `0xac13f4` supplies `0x306a18` through slot+0x14. Thus absence of
immediate branches to the helper did not imply it lacked native callers.

Queue step has an immediate caller at `0x1b144a`: the application obtains a
queue from context+0x40 and processes it in a bounded loop, checking elapsed
time against 30 before continuing. The full application scheduler is not run
by this fixture.

The name/context producer chain is:
`0x302ed8` typed asset loading → provider vtable slot+0x17c at `0x302fc4` →
`0x2ea048` → resolver `0x2f5c98` → factory `0x2ed2c0` → constructor `0x306aa0`.
The slot is present at `0xabf7b0` in actual provider vtable `0xabf634`.
The typed loader first gets a provider-owned value through slot+0xdc, extracts
its typed string/name with `0x2fa368`, and branches to this image resolver when
its internal type is 7. **This internal property type is not the RIC wire type
7**. The resolver derives its resource context from the native provider getter
`0x302870 -> 0x2eb32c`, uses its name cache, and copies the name into the queue
entry. No numeric RIC lookup appears in this traced chain.

The unresolved admission boundary is upstream of this typed, named provider
value—not the existence of a reload callback. An admitted operation must create
or change that provider-owned resource/name or enqueue the corresponding owned
entry. This test supplies native local state explicitly and does not establish
an external route. It also shows why retaining a successful one-shot pending
entry cannot alone be assumed to deliver continuous updates.

### Application-level typed-loader callers are MaskImage property adapters

The two application callers are now identified beyond their direct-call sites:

| Adapter entry | Typed loader call | Metadata pointer | RTTI name |
| --- | --- | --- | --- |
| `0x1ca4d6` | `0x1ca512` | `0x54c5e4` | `Hmi::Widgets::HmiLabelFading2D::CdaMetaInfoTemplate<Hmi::Widgets::HmiLabelFading2D::CdaMetaInfoTemplateBase>::Properties::CdaMaskImage` |
| `0x212f82` | `0x212fbe` | `0x572c44` | same |

The callable pointers occur at metadata table locations `0x54c5d0` and
`0x572c30`; no immediate direct callers were found in the bounded application
branch scan. Both take a scene-property value in r2, forward it as the asset
name to `0x302ed8`, request the default provider (r2=0), and assign a successfully
loaded handle through `0x213472`. The property is named `MaskImage`; these
functions are not themselves external RIC dispatchers.

`verify_mask_image_adapter.py` executes both native adapters and their failure
cleanup, recording exact forwarding at the typed-loader boundary. That boundary
returns modeled failure deliberately; no resolution or successful property
assignment is claimed. Both forward the supplied local string unchanged and
select the default provider. The prior reload fixture, separately, executes the
provider callback and package lookup. These are complementary bounded tests,
not a complete external-to-scene demonstration.

This identifies the upstream boundary as a **scene metadata property value**.
It does not demonstrate whether an admitted model writer can change MaskImage:
the generic metadata dispatch could have indirect callers, and none has been
promoted to an external interface here. Likewise, no claim is made that every
MaskImage value is compiled/fixed merely because its adapter metadata is fixed.
An actual external writer of this property, or an admitted named-provider
resource update, remains the necessary evidence.


## Current deployment boundary after these tests

The runtime image reload mechanism is real, including queued name resolution and ownership release. The examined application producers are MaskImage scene-property adapters; none of the tested paths establishes a head-unit operation that writes that typed name/provider or schedules repeated refresh. The CBS path supplies compiled icons only. The separately executed [OS loader candidate](HUD-VOLATILE-LOADER-CANDIDATE-2026-12-02.md) does not establish executable-image admission either.

These are bounded negative admission results alongside positive native rendering/resource behavior. They do not establish universal impossibility. Further deployment work needs a concrete externally reachable writer/registration contract for the named provider, or a legitimate volatile application loader with actual server/admission evidence. Repeating local constructor calls, changing debugger state, or treating numeric RIC IDs as scene-property names does not supply that missing contract. Original images, physical receiver and installed V1/V2 remain unchanged.


## Saved evidence

Source commit `42a28a5` is pushed to `v2-ux`. [Drive binding/onset evidence](https://drive.google.com/file/d/14QUFcePs1oNJWbtmXlzzeYzKiL0Z7Cu9/view) contains4,365 files: native reports, source, three new emulator scenes, raw state and visibility captures, transport streams and patch receipts. Compressed size10,136,395bytes; SHA256 `38bd1ed289a19263621701adf25a6e24c775fefcc55163e7867f6dd32cd62db6`. Zstandard integrity passed; Drive metadata matches size and reports owner-only permissions. Eight original image hashes were independently rechecked unchanged during packaging. Complete duplicate emulator images are omitted; exact original hashes and patch manifests are retained.

### Full native typed-path-to-reload execution and slot+dc correction

Further native tracing corrects an overly narrow description above: slot+0xdc
is **not simply a getter for a provider-owned stored value**. Its actual target
is `0x2e47a0`, which parses a path and resolves the special three-component
`/Theme:.../ThemeEntryCollection:.../ThemeEntry:...` case. Other paths return the
original input pointer. Type codes are Bitmap=7, Theme=0x1900,
ThemeEntryCollection=0x1921, ThemeEntry=0x1901. A scene property can therefore
supply `/Bitmap:<name>` directly; it need not first create a theme entry.

`verify_typed_asset_path.py` executes the actual parser, resolver, and cleanup
for a plain name, a typed Bitmap name, a Theme path against an empty registered
resource manager, and a numeric-looking Bitmap name. The numeric-looking input
remains the string name `16777224`; this does not translate it to a RIC ID.
All four cases pass, with exact parsed component/type reports.

More substantially, `verify_typed_reload_dispatch.py` executes **the full native
`0x302ed8` typed loader**, rather than intercepting it or invoking the reload
constructor directly. `/Bitmap:<our custom name>` passes through the actual
provider slot+0xdc and slot+0x17c paths, constructs its wrapper and owned reload
entry, and uses the actual provider queue. The same pending → native package
registration → queue tick → exact 408×132 pixels at binding boundary → detach
and empty queue sequence passes. No synthetic callback or replacement for the
typed loader, resolver, factory, constructor, or queue is used. Final GPU binding
remains intercepted; initialization uses local fixture provider/manager state.

The unresolved external boundary is now more precise: an admitted interface
must deliver the typed property name to a target consumer **and** make its named
package available (or otherwise supply that provider's resource). Direct native
local execution proves these pieces compose inside the receiver; it does not
establish their wire/service admission. Replacing the package after completed
binding still does not requeue the local completed entry in this bounded fixture.
No claim about absent scene observers or automatic repeated redraws follows.

### Composite metadata dispatch and serialized alias source

The generic caller of the MaskImage adapter is now identified and exercised.
`Candera::CompositeNode` method `0x308e28` (actual vtable `0xac1800`, slot+0xbc)
looks up a property alias in the map at node+0x1a8, obtains its target object and
metadata descriptor, and calls descriptor vtable slot+0x24. For the MaskImage
descriptor, this reaches `0x1ca4d6`.

Descriptor initializer `0x1fd0e4` constructs the real static metadata object at
`0x239e2f4`, installing vtable `0x54c5ac`. Class metadata builders call it at
`0x1b8176` and `0x210f9c`. `verify_mask_metadata_dispatch.py` executes this actual
initializer, native map insertion/lookup, composite dispatcher, and MaskImage
adapter forwarding. The map contents are supplied local fixture state, and the
typed-loader boundary deliberately returns failure. This establishes the
indirect dispatch contract; it does not establish an external setter, arbitrary
scene control, or successful rendering.

The actual alias-registration routine `0x308d50` validates a target's class
metadata and named property, then stores its descriptor with the target. Its
bounded immediate-caller scan identifies `0x32f3bc` in composite resource
loading. That loop consumes twelve-byte records from a parsed composite:
count at object+0x1b8, data at+0x1c0; record fields provide alias, target name,
and property name. It resolves the target through `0x309f2c` and then calls
registration. The composite resource is obtained through provider slot+0x104
at `0x32ee90`, after parsing an internal `Composite` path (type0x942), then
converted at `0x3301e8`. This is a concrete named, serialized composite-resource
source, not a demonstrated externally admitted model update.

The dispatcher is virtual; a bounded immediate-call scan has no direct caller
for `0x308e28`. Its existence does not prove that a receiver service exposes it.
No admitted service→composite alias→MaskImage chain has been demonstrated. The
remaining evidence would have to identify that virtual caller/ingress or an
externally admitted serialized composite resource. We have not established
that every possible virtual caller is absent.

Clarification for all replacement experiments using the shared `Native` helper:
its support hooks also suppress package notification routines `0x2eb3f4` and
`0x2ec4f4`. Therefore “replacement did not requeue” is a result for that bounded
fixture, not proof that actual notification/observer processing cannot requeue
or refresh a scene. The follow-up notification experiment below records its current harness limit.


### Serialized value caller verified

A bounded ARM/Thumb scan for indirect slot+0xbc calls found a concrete caller
at `0x32f880..0x32f898` in the composite loader. The loader obtains a value
through its resource cursor helpers, advances past its two-byte prefix, and
calls the composite object's slot+0xbc with the resolved alias and value.
The metadata fixture now executes this exact dispatch segment using the real
CompositeNode vtable. It reaches the actual alias map, descriptor and MaskImage
adapter with the expected typed name. Parsed record registers remain fixture
inputs, and the typed loader returns modeled failure in this particular test.
This is a native caller proof, not full serialized-composite parsing or an
externally admitted update. The separate typed-loader fixture tests decoding.

The concrete admission requirement is now a writable named composite/package
source plus a lifecycle operation that reloads the existing consumer. A compiled
composite property can supply the name; a named bitmap package can supply its
pixels. Neither observation demonstrates an external service accepting those
resources or continuous updates on a stock receiver.

### Native notification and graphics harness limits

Two additional experiments were retained privately under
`outputs/v3-named-external-followup-2026-12-02`:

- Removing the GPU binder interception reaches graphics routine `0x35192` and
  an invalid VFP instruction at `0x35196` before any completed binding. This
  fixture has no initialized graphics context. Zero repeated frames passed.
- Allowing actual package notifications, enabling VFP and initializing the
  default provider executes `0x2eb3f4`. The subsequent queue call reaches GHS
  exception runtime `0x39d9f0` and an unmapped read at `0x88`, with missing
  native TLS context. Registration completed; observer-driven refresh did not.

These are harness failures, not evidence that the receiver cannot refresh.
They must not be substituted for a successful external-delivery test. The
package-population experiment is documented separately in
[HUD-PACKAGE-POPULATION-2026-12-02.md](HUD-PACKAGE-POPULATION-2026-12-02.md).
Original firmware, installed V1/V2 and the physical receiver were untouched.


### Named-resource follow-up backup

Source commit `f6f29d0` is pushed to `v2-ux`. The
[Drive follow-up archive](https://drive.google.com/file/d/1OYXFMXWkTKn155ASA8JQYtwnThMBtKpf/view)
contains 236 source/evidence files, including both failed harness experiments.
Size 160,958 bytes; SHA256
`291b5f069f589d6510db2be02b5b27e9d417d4157e333d1a279a14cdaf798a80`.
Zstandard integrity passed, Drive size matches, and permissions show owner only.
All eight original image hashes were rechecked unchanged. Prior full scene
captures remain in the separate binding/onset archive linked above.

## Caller-search correction from the coverage audit

The later `composite-upstream.json` empty candidate result used interior addresses32ecb4/32f4bc. It is not evidence of absent composite callers. Correct create/apply entries32ed3c/32f4ac have verified callers through typed dispatch0x946 and named provider slot+0x104. [The coverage audit](V3-EVIDENCE-COVERAGE-AUDIT-2026-12-02.md#corrected-composite-caller-investigation) records exact call sites,36 native fixture cases and the still-unproved external source.
