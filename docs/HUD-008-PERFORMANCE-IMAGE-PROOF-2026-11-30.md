# Exact 008 performance-image proof — 30 November 2026

The original 408 × 132 performance HUD images A and B pass complete native bitmap construction and pixel comparison in the 008 emulator. External upload-to-windshield selection is still unproved; this checkpoint does not authorize a car display experiment. V1 is unchanged and the vehicle is disconnected.

This supersedes the constructor-boundary-only limitation in the earlier [008 checkpoint](HUD-008-DRIVE-RECOVERY-AND-EXTERNAL-COMMAND-2026-11-30.md). That checkpoint and its private archive remain valid historical evidence.

## Native image-message follow-through

The current replay also executes the actual 008 method-3 body parser at `0x1634ca`, variant reader, registered callback, application lookup, resource validation, slot selection, copying and registry publication. Both 408 × 132 performance-image bodies retain their exact RLE bytes and dimensions. A then B replaces the same registry entry. Native method-8 parsing and the resource-removal callback remove only the requested ID; an adjacent resource survives. The removed ID can be reused and removed again.

`verify_hud_perf_resource_008.py` separately checks the decoded-request handler and rejects an incorrect application handle for upload and removal. `verify_hud_perf_message_008.py` covers seven valid message bodies through native parsing and application callbacks. These checks use synthetic admitted connection/listener/application state and initialized empty resource slots. The outer TCP/SOME-IP header parser and client admission do not execute; execution stops after the application callback, before response transmission. No transport ACK, renderer commit, downstream cache refresh or windshield selection is inferred. The registry replacement result does not overturn the separately measured first-image behavior of the list aggregation cache.

The current bundle runner runs six image-focused verifiers: package, full bitmap, numeric cache, command selection, resource handler and message bodies. It no longer runs mode-storage or auxiliary-mode experiments by default. Their earlier results below are historical evidence, not steps required to replay the image work.

The larger windshield consumer remains the missing link. These are offline replay bodies, not an executable car test, and the fixture IDs are not live resource allocations. No new car experiment, repeated factory pattern, strip test or Hz test is added.

## What now passes

- Owned named-package registration, decompression, complete bitmap construction, exact 215,424 RGBA bytes for each image, repeated lookup, named-provider cache eviction, package removal, and subsequent lookup miss. A is removed before B.
- Native list aggregation cache insertion and lookup for the complete A/B images, followed by the actual RLE decoder and exact BGRA comparison. Output guards remain unchanged. Duplicate IDs retain the first image; a payload above 81,920 bytes is rejected.
- Native shared list reset invalidates its ten slots and permits ID reuse in synthetic state. This is **not resource-only cleanup** and is explicitly excluded from a proposed car test.
- With the original performance package registered and readable, the full debug-parser → tokenizer → command registry → imgviewHUD → fixed-name resolver chain rejects the custom package name, a PNG path, and a numeric ID. The error response is decisive; a zero handler return is not selection success. Session close and owned-package removal pass.
- 135 built-in resolver lookups, four missing/null cases, fourteen parser cases, six auxiliary mode payload cases, all 256 mode-byte reads/predicates, and three storage-status cases pass offline.
- All 256 native mode-byte writes/readbacks/restorations pass in emulated storage. Pending and failed completion are distinguished: a failed completion can occur after the byte changes. This supplies no live write authorization or durable-storage proof.

The two original fixtures show simulated 4,250 and 6,200 RPM, unavailable PSI, a 24-segment tach, five shift lights, and edge markers. They are not live telemetry.

## Reproduce offline

Use Python with Unicorn and Pillow installed, plus the private hash-pinned decoded 008 main image and initialized-data file:

```sh
python tools/prepare_perf_hud_proof_008.py --decoded /absolute/path/to/decoded008 --output /absolute/path/to/new-proof-directory
python -m unittest discover -s tests -p test_read_hud_mode_008.py -v
```

The output directory must be new. Six native verifier logs, original images and packages, reports, dependency versions, a readiness verdict, and SHA-256 inventory are retained. `READINESS.json` deliberately sets `car_ready` to false. Firmware and generated private evidence are excluded from Git.

The optional `read_hud_mode_008.py` is read-only and defaults to an offline plan. It is a prerequisite diagnostic, not the requested larger-canvas test.

## Evidence boundaries

The emulator supplies synthetic owners, provider/cache objects and OS allocation, synchronization, logging and response-transmission services. Native parser/decoder/selection instructions are not patched. Numeric-cache read/write pointers share synthetic storage. The new message replay executes application-level resource validation/publication in synthetic service state; outer client admission and renderer-buffer publication remain unproved. GPU scanout, factory-warning priority, persistent storage and a full live runtime are not emulated.

`imgviewHUD` selects 45 fixed names through 0x156378, independently of named-package lookup. The PiP destination callback at 0x2b7ecc consumes internal data event 0x1ee; an external publisher of that event is not established. Equal numeric IDs in IPC, FSM and data-event namespaces are not interchangeable. Initial firmware storage alone does not establish runtime IPC registration; the running-emulator snapshots below now check the fallback slots in one boot.

Further tracing of generic diagnostic routing reached 0x13e856 → 0x3b0e70. Its F016 branch reaches 0x1832ec, which consumes four big-endian rectangle fields with 1280 × 480 bounds. The downstream consumer at 0x183384 invokes the screen-read path with pixel format 0x1908/type 0x1401, and adjacent native strings explicitly identify screenshot conversion to PNG and transmission through DLT. This is screen capture, not evidence of uploading pixels or selecting the windshield. No car command is derived from this static observation.

The remaining `StartDisplayAPIXinput` command takes no image payload (native handler 0x1540f0 requires only the command argument). It enters mode 2 through 0x154c5a → 0x1556ca, obtains display dimensions through 0x154c34, and initializes video capture through 0x10e890/0x10e92e. The referenced native driver is `vci_imx_ipu1`, with a `companion` capture channel. This establishes a hardware video-capture route, not an Ethernet uploaded-file selector. No APIX or display-mode command was sent to the car. Hardware routing and windshield destination are not established by these static traces.

## Required next proof

Connect externally supplied, owned image bytes to the windshield image consumer using an externally reachable interface. Execute that exact selection path with A then B in the emulator; demonstrate withdrawal and owned cleanup through the same interface, including failure recovery. Only then build the bounded parked car verification. Internal callback invocation, shared cache reset, factory patterns, strip/Hz trials, and mode reads do not satisfy this requirement.

## Scene-loader follow-through

`audit_hud_scene_loader_008.py` adds 15 pinned call-edge checks and two executed native input-adapter slices. The scene loader at `0x1ac0fe` is called by `0x1b10ac`, which is called by the scene-loading state machine `0x1b1166`. Its loading operation at `0x2eb3a4` consumes a stream-list object; the nearby “could not load file” string does not establish an external file-upload command.

The internal asset-list dispatcher calls three adapters: existing stream (`0x1b2784`), memory (`0x1b27bc`), and file path (`0x1b27a0`). The memory adapter reaches `0x2fa718`; the file adapter reaches `0x2fa030`, whose native constructor copies a path string. The new replay executes each of the latter two input adapters up to its constructor boundary and verifies that its source pointer is preserved. OS allocation, TLS and exception-context setup are modeled. It does not execute file opening, an external request parser or rendering.

These paths reconnect to the previously audited internal asset dispatcher at `0x2b70a6`. Their descriptor type numbers are a different namespace from the RIC bitmap resource types. Supplying a numeric upload ID where these routines expect a local pointer is not a valid image-selection command. The current direct-call candidate scan found only the internal dispatcher calling these three adapters; it is not a complete indirect-call reachability proof.

The current main image contains none of the five examined strings `ExternalBitmap`, `SetExternalBitmap`, `ExternalResourceManagerId`, `FileSystemResourceManager`, or `PlatformImageLoader`. This is only a string-search observation, not proof that equivalent functionality is absent. No external scene-loader bridge has been established, and this additional replay is not a car test.

Reproduce independently with the same private main image:

```sh
python tools/audit_hud_scene_loader_008.py --image /absolute/path/to/5ffc-49800000.bin --output /absolute/path/to/new-scene-loader-report.json
```

The default six-check performance bundle remains unchanged. This supplementary verifier requires Capstone as well as Unicorn. V1, its installed binaries, and the existing car-test runners are unchanged.

## Preservation

Private replay archive: `Supra-HUD-008-Performance-Proof-2026-11-30.zip`, 7,827,381 bytes, 109 members. SHA-256: `acf5788d763e2b1d536668c49838e73b501d3f3e8a3555d702ed5ce93e109cd8`. All member hashes were checked after packing. Drive upload succeeded and metadata readback confirmed its name and byte count. The private receipt retains its access link. Source commit: `90de13f926f6d8a21884305cfde86fd1e1e5f449`. The previous private checkpoint remains in the owner’s Drive handoff; private access links are not reproduced here. No installed V1 file, startup wrapper, or Gold tag is changed.

Image-message follow-through archive: `Supra-HUD-008-Image-Message-Proof-2026-11-30.zip`, 6,922,103 bytes, 59 hashed members, SHA-256 `e044266122dd51faaa752ba5ad48a7eef95f816af4a7a7291545a7bdfda690fc`. Source commit `11ca69b34d85cb5cb2648e0f16514b2c79addf34`. Drive upload and metadata byte-count readback passed. The archive includes the current image-focused six-check replay, new message/resource evidence, source snapshot and the two pinned private input files. Its access link remains in the private receipt.

## Full archive and distinct-buffer follow-through

[Full local archive audit](HUD-FULL-ARCHIVE-AUDIT-2026-11-30.md) verifies all eight receiver inputs against the owner’s local full archive and inventories its supplied diagnostic definitions. A separate native two-state replay now publishes performance image A then B under the same numeric ID through the native pointer swap. The earlier first-image result applies within one cache state; it is not an across-buffer update prohibition. External scheduling and binding to the larger widget remain unproved. The default six-check runner is unchanged; the new publication check is an additional offline replay.

## Unchanged-firmware alternative

[Stock video investigation](HUD-STOCK-VIDEO-ALTERNATIVE-2026-11-30.md) audits the newer G30 HUD producer and independently replays 24 metadata combinations in exact008. The destination gate remains separate from frame configuration/context. Eight additional native commit cases pass. Neither result establishes external larger-windshield binding; receiver firmware and V1 remain unchanged.


## Native verification of table-derived publishers

`verify_hud_artwork_event_mapping_008.py` executes lookup 0x3fdc66 for all 244 unique source IDs in its fixed mapping at 0xb1da24, plus three absent-ID controls. Every mapped result matches the first native table entry; absent IDs leave the output unchanged and return false. None maps to desired video destination event 0x1ee or named-asset events 0x12a through 0x12e. This verifies the previously recorded static mapping with native execution; it is not discovery of a new route.

This closes the table-derived event-number gap for publishers using this lookup. It does not close other indirect publishers, establish universal unreachability, or provide a custom-artwork car test. Firmware instructions and table contents are unmodified, and no callback, transport or display operation runs. The verifier emits counts and target-match results without copying the vendor mapping table to public source.

### Video selection storage follow-through

`audit_hud_sink_storage_008.py` confirms desired-destination event 0x1ee has
one byte of storage at 0x2392455, referenced by table cell 0x51bd14. An
exact-literal search across all 16 supplied decoded main-receiver regions
finds that address only in the event pointer table. No exact pointer to
the table cell appears. The table base appears in three main-image literal
pools; inspected consumers are common event publication, comparison/copy,
dispatch and diagnostic reporting. This supplies no separate direct writer
or external windshield-selection command.

The older 1112-site publisher candidate report leaves 669 sites without a
resolved constant under its bounded linear analysis. Those are unresolved,
not proven irrelevant. Computed addresses and pointers propagated through
objects are also outside the exact-literal audit. Consequently neither
universal impossibility nor car readiness follows from these results.

Reproduce without network or vehicle access:

```sh
python tools/audit_hud_sink_storage_008.py --decoded /absolute/path/decoded008 --output /absolute/path/sink-storage-literals.json
```

The full-area goal remains unmet. No installed V1 or receiver files changed.

### Running-emulator observation of the selection byte

A bounded paired008 run watched writes to 0x2392455 through the developer
debugger. It observed one startup write at ARM PC 0x3a2bd8, LR 0x11190:
the normal startup clearing loop, with zero in both source registers.
The watchpoint remained installed during the external navigation-video
setup and withdrawal. No later watch stop occurred in the approximately
202-second observation; the final physical read was zero and the expected
main-image mapping matched. Watchpoint removal acknowledged successfully.

The external client used its current create-response envelope to plan the
existing measured navigation graph. Its 22 acknowledged transactions
included absent-before, descriptor-present, graph setup, withdrawal,
descriptor removal and absent-after. The receiver requested selection 1,
460×237. The client rejected that cluster destination before sending any
performance frame, then unsubscribed and completed protocol cleanup.
An earlier client attempt supplied only the response body to the envelope
parser and stopped after create; it is retained separately as a host-side
error, not receiver rejection or a selection test.

This connects the previously observed cluster-only request to a runtime
observation: this particular external graph did not write the desired-HUD
selection byte. It does not exclude other inputs, virtual-address aliases,
or indirect writers. Debugger stops and a single step perturb timing, so
this run is tracing evidence, not an uninstrumented rendering acceptance
test. No custom video frame, full-area rendering, visual-cleanup result,
or car readiness is claimed. The car remained disconnected.

### Follow-through on the 669 unresolved publisher sites

The earlier linear scan's 669 unresolved sites are now partitioned, rather
than treated as 669 independent unknown interfaces:

- 607 sites have a locally checked sequence that passes a stack slot to
  lookup 0x3fdc66, skips publication on lookup failure, and loads the event
  number from that same slot before publication. Two sequences branch over
  literal pools. The existing native audit of all 244 mapping entries
  applies to these event numbers; the mapping contains neither 0x1ee nor
  named-asset events 0x12a..0x12e.
- 59 sites yield constant candidates under a bounded control-flow analysis
  starting at a candidate Thumb prologue. None of those candidate values
  is a target event. This heuristic is not a whole-program reachability
  proof and does not by itself certify every incoming path.
- Three sites take the event number through a function argument:
  wrappers 0x2ce85c, 0x2ce874 and 0x2dc6ca. The reference scan finds ten
  direct calls to the flag wrappers and two to the queue wrapper, with
  no exact wrapper-pointer literals in the 16 decoded regions.

`verify_hud_dynamic_publishers_008.py` executes those observed callers and
the three wrappers in unchanged native code. Zero/all-set synthetic flag
inputs produce ten fixed events; separate and combined queue flags produce
0x1c1 and 0x1c0. Five cases pass. Publication delivery, queue operations,
mutexes and unrelated flag side effects are intercepted. These results
exclude the observed callers as the missing selector; they do not exclude
undiscovered indirect callers or establish an external command.

```sh
python tools/verify_hud_dynamic_publishers_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/dynamic-publisher-native.json
```

The private archive retains the candidate CFG analysis, local-pattern
classification, caller-reference scan and native results. This is a
specific reduction of an earlier analysis gap, not full-area completion.

The 59 constant candidates belong to ten candidate function entries. Native
execution of the largest, 0x2d0916, now matches all 35 candidate call sites
attributed to it. Four synthetic input combinations exercise settings
0/1/2/255 and flag values 0/1/255; they emit 41/41/42/42 events, respectively,
all in 0x27f..0x2af. `verify_hud_gate_publishers_008.py` executes the actual
branches and arithmetic, intercepting only one-byte event reads and event
delivery. It checks the native size table before supplying each synthetic
read. Private comparison matches each of the 35 call-site/event pairs to
the earlier CFG candidates. This does not cover every input combination.

At this stage, twenty-four candidates in the other nine functions had
only static evidence. The subsequent native follow-through below reaches
those sites and corrects the single-constant assumption. Neither replay
supplies external full-area rendering.

```sh
python tools/verify_hud_gate_publishers_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/gate-publishers.json
```

```sh
python tools/verify_hud_artwork_event_mapping_008.py --image /private/decoded008/5ffc-49800000.bin --output /private/artwork-event-map.json
```

A complementary 16-bit Thumb branch scan covers the full relative reach of publication entries 0x1910f0, 0x191178, 0x19117c, 0x1911fe, 0x1aa354 and 0x1aa360. It finds the two already known wrappers at 0x19117a/0x19117e. Its third apparent branch at 0x1aa3e4 is part of the literal pool skipped by the branch at 0x1aa3bc, not a new caller. This supplements the earlier wide-branch candidate scan and supplies no additional external source.

### Native follow-through on the remaining 24 candidate sites

`verify_hud_remaining_publishers_008.py` reaches all24 previously static-only call sites across1140 cases in the exact008 executable. The fixtures cover nine function entries; they include all256 byte-valued dispatcher inputs with payload bytes0/1/2/255, all16 low-nibble configuration modes for the display-selection aggregator with those four event-read fills, and repeated status calls to exercise unchanged-state branches.

This corrects the earlier single-constant characterization: site0x2cc980 emits0x1bb,0x1bd or0x1be according to the incoming branch. None of the observed events is0x1ee or0x12a..0x12e. The native observations therefore reduce the remaining candidate gap, but the heuristic report must not be treated as a complete list of each site's possible values.

The main executable is hash-checked and unchanged. RAM, configuration bytes and event reads are synthetic. Event delivery, diagnostic logging and three configuration callback wrappers are intercepted; no network admission, selection delivery or graphics operation is verified. Initial exploratory calls without those configuration callbacks failed at their uninitialized dispatch tables; those host-fixture failures were corrected, not counted as receiver rejection. This is bounded branch coverage, not universal input coverage or proof of impossibility. No car kit is admitted.

Private reproduction and packet-independent native evidence are retained in `hud-publisher-remainder-2026-11-30`. V1 and receiver firmware remain unchanged.

### Running IPC fallback-table check

A fresh bounded paired008 emulator boot supplied normal ignition traffic and ran to its65-second limit with exit0. Two read-only debugger snapshots, separated during that boot, found state2 at0xd5cd34 and all16 words at0xd5cd38 zero. Native0x142654 iterates those16 slots and calls only nonzero entries. Native0x1426f0 reaches this fallback when the descriptor lookup returns no entry; known descriptors instead use their own callback. The neighboring0xd5cd78 region is message-comparison state, not another callback table.

This replaces an assumption based on uninitialized firmware data with a bounded runtime observation. It supplies no registered fallback function to trace for an external full-area selector in this boot. It does not exclude registration in another state or prove all IPC inputs irrelevant. No new external message was sent, no callback was forced, and no code or register was changed. Debugger pause/resume affects timing; the paired emulator retains its documented auxiliary setup adaptations. Main-image mapping was checked against the pinned008 bytes.

The snapshots, boot logs and exact reader/driver are retained privately under `hud-runtime-ipc-2026-11-30`. No full-area custom rendering or ready car test results from this check. V1 and receiver firmware remain unchanged.
