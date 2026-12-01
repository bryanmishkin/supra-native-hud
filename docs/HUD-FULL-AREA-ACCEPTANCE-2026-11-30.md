# Full windshield area: acceptance and renderer correction

## Application admission follow-through

`tools/verify_hud_application_admission_008.py` executes ten exact008 create-handler cases at0x1a98e2 and two startup bind/rebind cases at0x1a9858. Matching configured profiles accept two distinct client application/vendor pairs and return the same prebound descriptor. A different profile, missing application, or wrong major version is rejected. No create case writes the application's binding pointer. The native binder accepts the first application and refuses a second binding. These are synthetic service fixtures; response serialization is intercepted, and network admission or rendering is not inferred.

An immediate-branch scan finds two binder call sites in initializer0x1a7728: service+4 binds object+0x100; service+0x78 binds the second application offset obtained from the original literal pool. This narrows the alternative-application hypothesis: the client identity strings are not an application factory in this handler. Indirect callers and other service families are not excluded by this bounded scan.

The transitive profile investigation now distinguishes the six registration entry points rather than treating every argument as an event/callback pair. Native execution of initializer0x1a0b4a records all553 statechart registrations at0x1911ee, including mappings obscured by literal pools in linear disassembly. Registration delivery is intercepted; this is not a rendering test. The separate0x1911f6 entry stores a one-byte category with a callback and must not be classified as a signal4 subscription merely because its first argument is4. The remaining work is following the relevant statechart registrations through their actions, without confusing data-event, statechart-event and lifecycle-category namespaces.

The owner's RGB, grid and measurement photographs establish successful rendering in the larger windshield rectangle during the car session. This is completed evidence, not an open visibility question. The outer grid border and measurement marker rows define the requested area. The associated factory surface is 408×132. A factory menu popup is not an acceptable substitute.

Completion requires our performance content in that area through an external interface, reproducible in the paired 008 emulator, followed by complete withdrawal and owned-resource cleanup. V1 and receiver firmware must remain unchanged. Do not propose another factory-pattern, narrow-strip or rate test to establish area availability.

The existing popup runner is retained solely as research. It is not the next car test for this goal.

[Navigation image limit proof](HUD-ROAD-IMAGE-LIMITS-2026-11-30.md): a fresh 204×132 external upload reaches the live road-image state byte-for-byte but does not render. Native dimension narrowing and row-fit checks explain why upload acceptance cannot be treated as permission to enlarge the navigation widget. A 150×36 control renders; full-area custom output remains unproved.

## Renderer correction verified

The captured GPU stream contains direct fills with destination multi-pipe tiling enabled and source multi-pipe tiling disabled. The renderer applied only the first pipe's rectangle, leaving stale pixels in the other part of the merged surface. Both rendering back ends now apply the destination pipe rectangles, preserving pixels outside them. This changes emulator rendering only, not the receiver's widget geometry or selection.

Replaying the same recorded command stream (3,139 draws, 305 display frames) with the correction returns the final HUD frame exactly to an earlier clean normal-speed frame: zero differing pixels. The old renderer leaves 11,343 differing pixels against that same reference. This is a replay proof of popup cleanup, not proof of a larger custom surface. The original trace and both renderings are preserved privately.

The HMIEmu suite passes 329 tests with three skips, including generated-surface software and OpenGL tests for independent destination-pipe selection and preservation outside the clear rectangles.

Patch: `tools/emulator-patches/vivante-destination-clear.patch`, based on HMIEmu commit `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`. Apply only to the emulator checkout. No vehicle executable or installed V1 file changes.

A fresh paired boot with the corrected renderer also accepted and cleaned up the existing 408×132 B006 image trial, but its held HUD capture shows only the normal speed display. Correcting the renderer therefore does not establish the missing full-area attachment. The trial is offline evidence and is not promoted to a car test.

## Successful factory path and remaining distinction

The successful A102 RGB/grid/measurement control selects the factory TestBmp node. In exact008, its control callback consumes selector, RGB and enable; its fixed-name lookup selects the factory image. The custom numeric upload registry is separately demonstrated. No external operation connecting our numeric resource to the TestBmp node has been demonstrated. The factory path's success must not be reclassified as unknown; the missing proof is substitution of our content through an allowed external interface.

Private originals: IMG_2252.jpeg (RGB), IMG_2256.jpeg (grid), and the clearer FullSizeRender.jpeg (measurement). They are preserved with hashes in the private evidence bundle rather than committed as firmware artwork.

## Additional routes checked

A fresh paired exact008 boot provided a read-only inspection of the live `NaviComingRoadHud` object. Its vtable is `0x5cce34`; the instance was at `0x13c12b8`. Both mode-12 dimensions at offsets `0x40/0x42` and other-mode dimensions at `0xbc/0xbe` were **230×36**. Native selection at `0x26a0a0` and height checking at `0x268022` use those respective fields. Changing between those two layouts therefore does not provide the requested 408×132 surface in this emulator configuration. This observation is not a claim about every possible vehicle configuration. No state was written, no internal function was invoked, and the bounded emulator run was stopped after inspection.

The native `drawCrossline` command was also checked as a possible way to draw original content without uploading an image. Two handler executions covered one full-area cross and three independent coordinate groups. Decimal/hex argument conversion and dispatch ran as native instructions; display initialization and surface acquisition were intercepted. Every draw and background-clear request selected surface 0, and initialization selected display mode 0. The native HUD image command instead selects mode 1. The coordinate command supplies no destination argument; it does not establish a custom windshield drawing path. No graphics execution, external command admission, or car readiness is claimed by this handler test.

Private reproducible evidence: `hud-vector-route-2026-11-30/probe.py`, `report.json`, `live-road-widgets.json`, and `read_road_widget.py` in the saved evidence archive. The initial narrower heap scan found no object; the successful scan covered virtual addresses `0xc60000..0x6000000` and validated the firmware's physical mapping against its first 64 code bytes before inspection.


## Speed-limit and warning comparison in progress

Exact008's SliTsm widget registers named render properties at 0x2948c8. The input callback at 0x294b3a handles event 0x206 as a nine-byte structure: digits, units, shape, crossed-out, unsure, darkened, yellow, red and ISA outline. Event 0x20a supplies an outline float. Native execution with three distinct structures in each of display modes 0 and 1 confirms conversion into the corresponding float fields; the native property-registration calls associate those fields with their names. The ordinary input branch does not take an image identity, pixels, position or dimensions. This is evidence about this callback, not proof that every speed-sign interface is closed to custom content.

`tools/verify_hud_speed_sign_inputs_008.py` requires the exact main-image hash and supplies a synthetic object. Property registration is intercepted; parsing, copying, comparisons and float conversion execute native instructions. No external admission, rendered geometry, complete shader behavior or live warning changes are claimed. Full paired-emulator rendering and the upstream input mapping remain to be traced.

The named belt-warning and rear-seatbelt show/hide actions in this build point to return-only stubs (0x1a7560/0x1a7562 and 0x1a751c/0x1a751e). These names cannot establish the source of the owner's visible seatbelt graphic. The separate check-control HUD selector at 0x2c91b2 handles a message identity and publishes internal events; its image lookup and the correspondence to the captured seatbelt observation remain unverified. Do not equate the inactive named actions with absence of a factory seatbelt graphic.

```sh
python tools/verify_hud_speed_sign_inputs_008.py --image /private/decoded008/5ffc-49800000.bin --output /private/sli-inputs.json
```

### Voice-control candidate: native selector traced

The retained voice capture is a separate useful comparison: model 0x6e,
B00E type 0x2f / variant 10, and icon references 0x07000059 through
0x0700005c. The exact008 speech HUD implementation has a distinct selector
at 0x24d68c. Its base consumes local events 0x18f, 0x19a and 0x19e;
0x24bd0c checks for internal model kind 6 before obtaining the selected row.
The icon reference is passed to the derived selector through vtable +0x84.

`tools/verify_hud_voice_selector_008.py` executes that unchanged selector
with eight synthetic inputs. The four captured icon references choose
transitions among fixed element IDs 0x5c–0x61. A bitmap reference
0x01000008, text reference 0x0300002c, null and 0xffffffff all take the same
fallback transition sequence. The downstream transition helper 0x24d86a
is intercepted and logged; these are local selector results, not rendered
pixels or external transport evidence. State values are retained numerically
without assigning unverified show/hide meanings.

This narrows the voice investigation: the icon-selector argument itself
is not forwarded as an arbitrary bitmap reference by this function.
It does not establish that every voice content field is restricted, nor
prove its geometry. Remaining work is the selected row's text/content
consumer and the actual windshield element bounds. No vehicle, V1, or
receiver firmware changes were made.

Reproduce from the repository root:

```sh
python tools/verify_hud_voice_selector_008.py --image /path/to/5ffc-49800000.bin --output /path/to/voice-selector.json
```

Requires the same Unicorn environment as the other exact008 native verifiers.

### Voice content lookup and external rendering follow-through

The selector's downstream IDs 0x5c–0x61 resolve to animation entries. They
control the voice graphic's color, unfolding, waiting and wave animations;
they are not six independently addressable bitmap surfaces.

The base voice update at 0x24bd76 takes the selected row's title reference
and calls 0x2b3370. That lookup searches 30 text-cache entries with stride
68, returning the cached text after the matching ID. The title consumer
at 0x24bf08 hands it to the text-node update at 0x20f208. The reproducible
`tools/verify_hud_voice_text_lookup_008.py` executes the lookup with a
synthetic cache: the populated text ID resolves; an unpopulated bitmap ID
and the absent sentinel do not. This tests this cache only, not every
resource route or a blanket resource-type prohibition.

A fresh paired008 boot accepted ordinary external B00E messages for voice
model 0x6e and two text resources. Its windshield output visibly showed
`RPM 4250` under the microphone on the right. The second row content field
contained `BOOST -- PSI`, which was not visible in that capture. Replacing the text resource alone did not refresh the displayed RPM: it
remained 4250 despite the replacement acknowledgment. The run then withdrew
the model and removed both resources with absence checks. The private visual
report records observations separately from the acknowledgments.
This is a voice-widget text route, not proof of custom artwork filling the
408×132 grid area, and is not an admitted full-area car kit.

An earlier 240-second boot produced no frames and logged message-queue
allocation failures before display initialization. Its voice test sent no
requests. It is retained as a failed boot, not a negative content result.
The subsequent normal boot produced frames and accepted the external test.

The follow-up voice run repeated the model notification after replacing the
text resource. It still displayed 4250, so dynamic text replacement is not
proven by either acknowledgment sequence. Its stable normal baseline allows
an exact cleanup comparison: zero changed pixels on both HUD and cluster
after withdrawal and verified removal of both resources. While visible,
the HUD difference occupied x=284..375, y=78..168 (92×91 in the 480×240
emulator frame); the cluster had zero changed pixels throughout. This is
an observed footprint for this content, not a proven maximum widget bound.
The test finished before the 240-second emulator watchdog exited normally.

### Check-control warning artwork: provider and descriptor trace

The warning path is distinct from the voice animation selector. The CcHUD
widget callback at 0x22fcc0 consumes internal event 0x2b3 and passes its text
and bitmap descriptor pointers to the CcBase setters. The bitmap consumer
at 0x2d75fc reads width, height, format and data from the descriptor before
constructing its graphics resource. This is an internal pointer interface,
not an external upload command.

The stock check-control provider is installed by 0x2d2108 through
0x2def68; its function table is at 0x688f38. Its bitmap getter at 0x2df09e
resolves a message ID through 0x2defa0 and selects descriptors from compiled
asset tables. `tools/verify_hud_checkcontrol_provider_008.py` executes this
unchanged getter for message IDs 0..2999, item 0, locale 0x81. There were
768 non-null results, covering 95 distinct descriptors. Every returned
descriptor was 64×64, with format 16 or 32 and its pixel-data pointer inside
the firmware image. No uploaded-resource registry was populated by the test.
The verifier asserts the dimensions, formats and descriptor/data address
ranges; generated per-message details remain private.

This establishes the source and size of those warning assets, not the
identity of a particular seatbelt warning, all locale/item combinations,
maximum widget geometry, or an exhaustive absence of an external route.
The producer at 0x2d1112 publishes event 0x2b3 at 0x2d1562 after its
check-control selection and asset lookup. An external command binding our
uploaded performance artwork to that descriptor is still unproven. No
internal pointer manipulation is proposed as a car test.

Reproduce with the existing Unicorn environment:

```sh
python tools/verify_hud_checkcontrol_provider_008.py --image /path/to/5ffc-49800000.bin --output /private/path/checkcontrol-descriptors.json
```

## Historical completion audit after receiver follow-through — superseded status

The full408×132 goal is not complete. Current evidence proves the factory area, externally uploaded custom pixels in a28×28 table icon, and pixel-exact cleanup for three stabilized table cases. It does not prove externally selected full-area custom content, readable full-area performance information, full-area A/B updates, or cleanup of such a full-area sequence. Therefore no corresponding car installation/test is ready.

The missing external binding has persisted through the table destination measurement, execution of all24 previously static-only publisher sites, and two running-emulator IPC fallback-table snapshots. Those checks narrow specific hypotheses but do not establish universal impossibility. The known native named-package loader and internal video selector remain insufficient: invoking them from an emulator fixture is not an external interface.

At this checkpoint there is no remaining evidence-backed experiment identified from the inspected artifacts. Resumption requires new interface evidence: for example a trace of an actual factory transition selecting full-area content, receiver-specific interface documentation, or a demonstrated stock custom-content command. Such evidence may or may not exist; another factory grid, the same icon upload, or forced emulator selection would not supply it. Existing firmware, captures and archives need not be supplied again.

The objective remains unchanged. This is a blocked implementation checkpoint, not a claim that the stock receiver can never do it and not permission to modify receiver firmware or installedV1. No vehicle commands were issued during this audit.

## Resumed investigation — active, not exhausted

The owner resumed the objective. The preceding statement that no remaining experiment had been identified was premature. Full-area renderer/provider binding, the ordinary head-unit Ethernet producer, archive-content reconciliation of emulator configuration, and complete startup/transition replay remain concrete avenues. None is replaced by another factory grid or an internally forced selection.

Two fresh normal paired-emulator boots each captured 185 calls to the native widget provider setter at `0x19fb2e`. All observed calls supplied provider `0x29ce6c8`. The full-area TestBmpHUD widget was among them: vtable `0x607f20`, provider vtable `0xabf634`, return address `0x3183f0`. The second capture also compared the executing setter bytes with the supplied 008 image and retained the loader context and provider object. The initial attempt stalled at the debugger handshake and produced no usable capture; it is not a negative renderer result.

The indirect loader call is ARM `0x3183ec`, through widget vtable offset `0x14`; its provider argument comes from loader context offset `0x10`. This explains why the earlier direct-branch scan did not enumerate the scene-loader call. Of the 185 observations, 53 returned directly to this loader and 132 through the derived setter at `0x20f082`. This is observed ordinary startup binding, not an external resource-registration command. The provider's bitmap-manager reference at offset `0x9c` points to `0xd12a80` in the captured boot.

The prior private working note identifying `0x607824` as the TestBmpHUD widget vtable was incorrect: that neighboring literal belongs to another structure. The constructor at `0x297f46` loads the actual widget vtable `0x607f20` from `0x298170`, confirmed by both runtime captures.

The captured head-unit binary has a separate display-switch callback at `0x2c4e98`. It forwards through an observer and queued notification; getters at `0xb97f44`, `0xb97f98`, and `0xb97fec` are consumed at `0x37ce5c`, which copies selection, resolution and aspect-ratio data into notification state. This is static tracing, not proof that the head unit originates a windshield-selection command. The ordinary Ethernet producer remains under examination, separately from the previously rejected MOST terminal branch.

Reproduce the private startup-capture summary with `python3 tools/analyze_hud_provider_bindings.py /private/provider-runtime-verified.json`. The analyzer reports observations and explicitly leaves external custom-content proof false. No installed V1 files, receiver firmware, vehicle settings or vehicle connection were changed. The full-area car test remains unready; work remains active.


## Captured startup replay and archive-content follow-through

Three successful local paired-emulator runs replayed captured factory client-1 B006/B00E creation-led sequences: baseline 16 requests, radio transition 20 requests, and navigation/radio variant 21 requests. All received matching success responses. Per-stream bytes/order were retained and flows merged by capture timestamps, with compressed delays. These are not full CAN/network/video replays. The first radio attempt failed parsing before transmission; the first navigation attempt closed before any successful response. Neither is counted as a negative interface result. The navigation rerun waited for both normal resource registrations and completed with exit zero.

Read-only runtime watches observed only startup clearing of the destination signal and the 16-slot fallback callback table. Both remained unchanged during the three completed replays. Registration-entry breakpoints in the radio and navigation runs observed two startup registrations at 0x2e5bf8, both using manager 0xd12a80 and owner 0x2393fd4, returning to 0x1ac493 and 0x1ac4af. The executing entry bytes matched exact008. No subsequent registration/removal was observed during these two replays. This reconnects to the already documented internal memory/stream adapters; it does not establish external admission. The adjacent adapter 0x1b27a0 is the file-path adapter, not package removal. The navigation after-frame shows normal speed information, not custom performance content.

A broader inventory contains 105 distinct capture hashes and 19 distinct creation-led factory sequences; one capture was rejected for a TCP gap. Not all variants have been replayed. Midstream sessions, other client IDs and other services are outside that inventory's selection.

Archive-content search inspected 188 ZIP archives, 139,178 selected entries / 703,436,884 bytes, deduplicating 35,862 contents, for coding/projector capture evidence. Forty unique matches were reviewed; no positive vehicle coding block was identified. All 50 size-skipped selected entries were subsequently read (15 unique contents). Searches were limited by selected file types and did not recursively unpack nested archives, so this is not an exhaustive absence claim.

The ordinary Ethernet object's constructor selects its implementation through 0x3479ec (kind 1), then 0x347f38 and 0x347dec. The latter constructs the generated object at 0xbf9eb4; its identifier getter 0xbf84b0 returns 0xc9. Property notification forwarding is observed statically, but graphics destination control has not yet been connected to this path. The similarly named legacy MOST initializer is not substituted for this investigation.

Work remains active. No vehicle writes, installed V1 changes or receiver firmware changes were made. Full-area custom content and its cleanup remain acceptance requirements; no full-area car test is claimed ready.


## Ethernet facade classification and nested archive inventory

The concrete CEthernetKombi vtable at 0xee1518 was inspected through offset 0xb8. Most entries forward property reads/subscriptions/notifications, followed by lifecycle methods. The three command-adapter slots 0x20, 0x6c and 0xa8 reach StandardCCMessage, RouteDestinationElectricHybrid and RangeMapInformation respectively. `verify_ethernet_kombi_actions.py` executes these concrete vtable thunks and native adapters for connected and disconnected fixtures (six cases). Each serializes six or eight scalar fields and reaches its expected send boundary only in the connected case. Serializers, send and logging are substituted; this is head-unit control-flow evidence, not receiver rendering. These inspected slots provide no uploaded-image or display-selection command. This facade must not be mistaken for the separate RIC graphics producer, whose session/resource paths are recorded in PIP-SESSION-BINDING-2026-11-18.md and its follow-ups.

Recursive metadata inspection of all 108 distinct retained nested ZIP/TAR archives read 228,742,946 archive bytes, with no read/format/limit errors. No members had the selected interface-document/coding-file suffixes (.prg, .ipo, .pdf, .docx, .odx, .pdx, .arxml, .a2l, .cdd, .idl, .fbs, .xsd, .ncd, .cafd). Numerous source/header/Markdown files are present; extension absence does not rule out interface evidence inside source code or proprietary formats. This closes the nested-archive metadata gap, not arbitrary semantic absence. Private inventories retain extension counts and bounds.

Reproduce the command-adapter check with the pinned captured controller:

```sh
python tools/verify_ethernet_kombi_actions.py /private/NavNBTEvoController --output /private/ethernet-actions-native.json
```

No vehicle was contacted. Full-area external rendering remains unproved; the objective remains active.


The nested-source content follow-up inspected 1,514 distinct text/source/header contents using the recorded coding/projector/external-bitmap terms. Its five matches were copies of our existing identity documentation and scene-loader audit, not newly recovered engineering interfaces or vehicle coding. This is a bounded term search, not a semantic proof over every source file.

A fresh upstream check found HMIEmu still at 4323d0bd9c0cc57b5239618a5ed2f24f325939c6 and the G30 PiP PR232 still at bd60955c35b3a3655a23dcb2eedf64581f563b70. The checked issue226 discussion adds no demonstrated Supra full-area command beyond the previously reviewed G30 work. Upstream sources: https://github.com/st1ng/HMIEmu and https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/pull/232 . No issue/comment was posted.


## Startup-variant native roundtrips

A fourth successful paired-emulator replay used a different retained 13-request B006 variant together with its three B00E requests. All 16 received success responses; client and boot exited zero. After startup, no destination-signal, fallback-table, or package registration/removal change was observed during this replay. This is another bounded negative result, not proof that all factory transitions have been exercised.

The 13 distinct 13-request B006 sequences differ only in their tenth request, method9/tag1 (CCPInfo). Executing the pinned controller's native serializer at 0xbbec7c reproduced all 13 captured member payloads exactly. Only payload offsets14,50,51,57 vary; these map to native object scalar fields +0x10:u16, +0x60:u32, +0x68:u16. The serializer supplied only stream snapshot/write boundaries. Object-field names are not inferred solely from those offsets. These variants do not introduce a new command or variable-length artwork payload; receiver effects of every scalar combination have not been tested. The initial exploratory object map includes an invalid pointer fixture at +0x54; that case is not counted as a successful verification.

An all-service inventory of the selected startup capture also contains B001/B002/B003 requests to endpoint .97. Existing receiver-identity evidence identifies cellular-operator notifications on B001 from that endpoint. It must not be assumed to be the receiver's function processor or replayed into .96 as equivalent control traffic. The earlier graphics-only replay scope remains explicit.

The objective remains active and unchanged. No full-area custom performance rendering or cleanup is proved by this work. Installed V1 and receiver firmware were not changed, and no vehicle was contacted.


## Factory navigation-cycle replay

A composed replay now runs the retained 64-request factory B006 navigation cycle after the 16-request captured startup. The stream hash was checked against its retained inventory and its destination/handle checked before use. All80 requests received matching successful responses; client and paired-emulator boot exited zero. No debugger was attached, no internal destination was forced, and the existing lab profile was retained. This is a cross-capture composition with compressed delays, not a claim of replaying the entire original vehicle state or network.

State-change screenshots show ordinary factory navigation on both the HUD and cluster. In the late state2 screenshot the HUD displays a street label, U-turn arrow and400ft distance. The captured stop sequence removes the navigation; its late HUD frame equals a separate no-navigation boot's late HUD frame pixel-for-pixel. This is factory-guidance withdrawal, not full-area custom-content cleanup. Earlier guidance-state1-only replays did not supply this active sequence.

The initial instrumented attempt at the shorter seven-request transition closed before any response and is not a negative rendering result. A subsequent black-box run accepted all23 startup/transition requests. A maintained35-second connection run confirmed the HUD's temporary fuel warning disappears while that shorter sequence still has no visible guidance. The unmonitored-wait intermediate attempt is not used as connection-liveness evidence.

This establishes a reproducible external factory-guidance baseline for a runtime provider/destination trace during actual active guidance. It does not establish an externally registered full-area artwork package, enlarge a widget, or make the performance-HUD car test ready. V1 and receiver firmware remain unchanged.


## Active-guidance package/destination watch

A follow-up attached read-only debugger watches only after a fresh HUD frame, then replayed the same80 accepted requests. The active state2 HUD frame and cleared late HUD frame each match their uninstrumented counterparts pixel-for-pixel. During this accepted active-guidance interval there were zero hits on package registration/removal entries0x2e5bf8/0x2e5c88, destination byte0x2392455, or the64-byte fallback table0xd5cd38. Before/after destination remained00 and all16 fallback slots remained zero. This extends the earlier startup-only observation to actual visible factory HUD guidance. It does not show that every possible external sequence behaves this way.

The early-attached attempt delayed startup and closed before any successful response; it is retained as a failed harness attempt, not a negative guidance result. The late-attached run's request bytes were unchanged. The debugger changes scheduling, so the separate matching uninstrumented output remains important evidence.

The working factory-guidance sequence therefore supplies no observed new named-artwork registration or video-destination transition. Full-area custom artwork, its A/B updates and its cleanup remain unproved; no corresponding car test is ready. No receiver firmware or installed V1 changes were made.


## Native profile dependencies and receiver consumers

The goal remains active. `tools/verify_hud_profile_dependencies_008.py` executes the original hash-pinned 008 function-processor instructions at 0x10eadb0 and 0x10eaeb2, including their native publication store. It uses synthetic coding buffers and mode2, with no instruction hooks or substituted callees. The retained result records 3,072 single-bit cases and 16 type-nibble cases: 6,178 native calls including baseline. Nineteen bit changes affect the baseline outputs. This establishes local dependencies, not exhaustive interactions or a valid vehicle coding profile.

Static follow-through identifies six immediate signal4 subscription sites. Their callbacks consume bits2,4,3,7,5,5 respectively. Observed outputs include 0x164, navigation0x188, menu0x198, 0x1a3, 0x1e9 and 0x205. The last callback also calls 0x2ce648, which still requires transitive tracing. These callback classifications are static instruction evidence, not new runtime rendering proof, and the six-site list does not exclude indirect registrations. No configuration bit is yet demonstrated to select custom full-area content.

Reproduce the native dependency check:

```sh
python tools/verify_hud_profile_dependencies_008.py --image /private/original-5ffb.bin --output /private/native-dependencies.json
```

Next work follows the receiver consumers and complete head-unit selection sequence. Neither investigation is exhausted. The acceptance target remains external full-area custom content, A/B updates, and complete cleanup. Installed V1 and receiver firmware are unchanged; no vehicle was contacted.


## Executed profile consumers and negotiated video

`tools/verify_hud_profile_consumers_008.py` executes the six identified signal4 callbacks in396 synthetic cases (zero plus32 isolated bits, under two unrelated-signal gate fixtures). The native helper0x2ce648 also executes. Only scalar signal reads and publication delivery are substituted. Published IDs are0x163,0x164,0x187,0x188,0x198,0x1a3,0x1e7,0x1e8,0x1e9,0x1ea,0x1f9,0x205,0x208; none is the independent destination0x1ee. Subscriber delivery is not executed, so transitive selection is not ruled out by this result. Static subscription analysis resolves263 of277 immediate sites; six select signal4, and14 remain dynamic or unresolved. This is not complete indirect-call coverage.

A new uninstrumented paired008 run honors the actual DisplaySink request, including its initial cluster selection, instead of aborting before supplying frames. It sends87 performance frames over the emulator's video input, followed by one transparent frame. Both the native owned-maneuver metadata and the reference map metadata produce the same captured pixels: performance artwork in the cluster, factory guidance on the HUD. The only sink request remains selection1,460×237,scale1. All22 Guidance transactions succeed, including withdrawal and resource absence; both client and boot exit zero.

The cleared cluster matches its pre-test frame exactly. The HUD baseline and cleared frames differ because the factory warning/display state differs; universal pixel-identical cleanup is not claimed. This test closes the missing-running-video condition for this sequence. It does not prove windshield selection, the actual car's physical video wiring, or full-area cleanup. No car test is admitted.

Reproduce the callback slice with the exact pinned008 image:

```sh
python tools/verify_hud_profile_consumers_008.py --image /private/5ffc-49800000.bin --output /private/native-consumers.json
```

Private evidence includes the complete local-only video runner, request/reply bodies, source copies, screenshots and comparison report. No vehicle was contacted; V1 and receiver firmware remain unchanged.


A second uninstrumented boot applies all13 retained CCPInfo member variants while native-metadata performance video runs, committing each and observing for two seconds. The payloads are copied from the previously native-roundtripped records; this is a composed active-video experiment, not13 independent cold boots or full factory sessions. All48 Guidance requests succeed;121 performance frames and one transparent cleanup frame are sent. The only DisplaySink request remains cluster1,460×237. All13 HUD captures are pixel-identical; the cluster changes after its first captured case while the video settles. Withdrawal and absence checks succeed with no recorded cleanup errors; client and boot both exit zero. These13 captured scalar variants do not produce a windshield selection in this sequence. No inference is made about uncaptured values, different complete startup state, or actual physical video wiring.

## High-intersection geometry capability

The external high-intersection route was checked as a possible vector drawing input. The saved normal-boot B006 response advertises model7 but no model31 (ManeuverHighLinkList). `tools/verify_intersection_geometry_capability.py` executes the pinned controller's actual tag19 decoder and configuration setter. Picture support is1; metadata support is0. Its native active-route-link, all-intersection-link and passing-link limit functions each return zero for requested counts0,1,64,65535 (12 cases). The sender calls a type-dependent gate before converting the link-list reference. Native follow-up shows type31 takes its default true branch even without an allocation; that gate must not be described as proof of model31 admission. The advertised contract does not supply a shape-point-list slot, but receiver-side admission and consumption still need checking. These are sender capability results, not a receiver rendering experiment or a proof about every configuration.

The application-admission fixture now uses the firmware's actual `BMW.IC.List` profile string alongside `BMW.IC.Guidance`. All12 create/bind cases still pass. Earlier private archive revisions using a synthetic Roadbook name should not be treated as evidence that that profile exists in this receiver.

Two native SOME/IP debug helpers were also tested across all16 selectors each. Selectors14 and15 emit fixed messages0xe8 and0xea;0..13 do nothing. Delivery is intercepted. The callers mask the debug selector to four bits. These32 local cases establish no uploaded-pixel or arbitrary destination payload, and do not establish network admission to the helpers.

Receiver follow-through executes the original GuidanceApplication model predicate at0x2bb160 (vtable+0x3c) for259 inputs with no intercepted calls. It accepts16 model types and rejects31. This supplies a receiver-side reason the separate geometry-list route cannot be used through this application, beyond its missing advertisement. It does not rule out other services.

## Expanded capture and startup coverage

The all-client TCP review now covers105 unique retained captures. It finds24 B009 selection notifications and22 completions; every decoded selection is1,460×237,scale1. One capture has a TCP gap and two streams contain unframed remainders, so those bytes are excluded rather than interpreted as absence. A separate UDP pass covers133,484 datagrams /130,857 framed SOME/IP messages (corrected after separating mDNS) across the same105 captures without parser errors; no B009 application message appears. This is still a captured-interval result, not proof that windshield selection is impossible.

Four additional independent paired008 boots replay the layout, shortened-startup, extra-request and binding-startup capture variants (18,11,21,20 requests respectively). All70 requests return success; clients and boots exit zero. Their held HUD screenshots are byte-identical. No debugger or forced destination was used. These runs replay factory setup only, with no custom video producer, and are not custom-content or cleanup proofs. An initial layout attempt was rejected by the boot runner's duration bound before startup and transmitted nothing.

The wider method inventory includes all clients and framed directions, not just client1 creation-led sessions:102 service/method/kind/client signatures and19 B006/B00E model-envelope shapes. This adds coverage without turning unknown byte fields into coordinates. The private inventory preserves source hashes, examples and excluded stream ranges.


## Healthy video and alternate diagnostic display route

A fresh paired008 performance-video run reports PiPStatus_OK, PiP_Ready and PIP_On while the negotiated destination remains cluster1. Read-only snapshots show normal HUD navigation visibility and destination0x1ee still00. The client, probe and120-second boot each exit zero. Debugger pauses can affect timing; this is a status observation alongside the earlier uninstrumented video proof, not a new full-area rendering result.

The separate StartDisplayAPIXinput command was executed in native slices to the display-driver boundary. It passes mode2 to0x1556ca, which selects `imx6_lvds_dual_60hz_ipu1`. Native0x155844 passes that driver to the open boundary. Mode1 uses the distinct `imx6_rgb_ipu2` driver. Five cases retain all arguments and support substitutions. No driver initialization or external diagnostic admission is claimed. This resolves the earlier uncertainty about this command's selected driver; it does not supply the missing HUD selector.

The23 actions returned by the retained profile state-engine experiments now execute in46 scalar fixtures. Their only intercepted data publication is backlight0xe5; none writes destination0x2392455. Native flag and queue stores execute. Event delivery, timer/task scheduling, animation start and a scalar getter remain explicit support boundaries, so these results are not a complete transitive closure. No car command was issued, and receiver firmware and installed V1 remain unchanged.


## Runtime subscriber coverage

Seven dynamic subscription wrappers were observed during a normal120-second paired008 boot; all seven were reached, producing eight registrations. Their inputs are0x191,0x193,0x1d9,0x1dc,0x1e1,0x1ee,0x1cd and0x1d1. Two additional native initializers resolve the seven other previously unresolved1911e2 call sites (one loops over four signals). None supplies another signal4 subscriber. These results close the14-site gap in that bounded immediate-call inventory, without claiming all possible runtime callers.

The navigation aggregator is an additional subscriber to0x1ee through its dynamic wrapper. Its actual vtable callback0x2b60ca ignores that signal:256 native object-flag cases leave the object unchanged, with only mutex operations substituted. It reacts to0x1e1 on its other branch. The ignored subscription must not be mistaken for a new destination publisher.

A second normal boot reads all five data/state subscriber tables after a fresh HUD frame. Counts are281,68,142,41 and552. Their signal4 callbacks are exactly the six already executed;0x1ee has the navigation callback and the known sink callback. No other sampled subscriber family contains either signal. Code mapping is checked before physical reads; no memory writes, internal destination override or firmware changes occur. Probe and100-second boot exit zero. This is ordinary-boot table coverage, not proof about every possible future registration or external input.


## Serialized parent geometry and deferred events

The exact008 NAND scene was independently decoded again with its logical-package hash checked. All42 serialized HUD2D groups have unit parent scale. The42 text-label definitions have widths0,34,44,46,58,67,195,204,219 or230; no stored parent enlargement makes these408 pixels wide. The19 HUD3D meshes remain separately inventoried. This is serialized geometry, not a claim about runtime animation, camera projection, optical size, or every dynamic drawing call.

Eight deferred event IDs identified from the earlier action/timer edges were exercised alone, then after each of18 profile events in162 ordered state-engine steps. Those sequences produce22 distinct actions,11 additional to the earlier23-action inventory. The22 actions execute in44 scalar fixtures. Only backlight0xe5 is published and no destination-byte store occurs. Native queue stores run, while scheduling, animation start and scalar reads retain the earlier explicit boundaries. The fixed deferred-event ordering is a synthetic coverage fixture, not proof that all those events are naturally reachable in that order. The combined action inventory now contains34 distinct actions, not a complete state-space exhaustion.

These results do not admit a full-area car test. V1 and receiver firmware remain unchanged; all work was offline.

## Navigation-video scene attachment

An exact008 NOR/NAND scene inventory finds one serialized PiPNavi widget, in `ki_3d`, attached below `Pos_3D_RightArea/ki_Navi_3d/ki_NaviPiP`. Neither HUD scene declares a PiP widget. The two previously ambiguous update-table references belong to PiPNavi and its PiPNaviBase superclass, not two different display destinations.

A normal120-second paired boot observes one base constructor; a subsequent read-only snapshot finds its completed PiPNavi instance and the full cluster parent chain. A second120-second boot supplies the existing external performance-video sequence while observing both constructor paths and the native update routine. It observes one base construction, one derived construction and1,090 updates of that same cluster instance; no additional instance appears in the95-second observation window. All22 Guidance transactions succeed,88 performance frames and one cleanup frame are supplied, and client and boot exit zero. The only sink request is still cluster1,460×237. Hardware breakpoint pauses affect timing; this observation is not an uninstrumented rendering or exhaustive future-instantiation proof.

Five exact008 native visibility fixtures independently confirm that a widget updates only when its node and ancestors are visible and no different visible owner holds the PiP singleton. These synthetic trees intercept downstream graphics operations; they do not demonstrate an external scene-creation or reparenting interface. The earlier004 fixture is no longer the only evidence for this arbitration behavior.

This establishes an additional missing prerequisite for the proposed navigation-video route: a windshield rendering consumer, not merely a different sink negotiation. It does not prove every other drawing route impossible. No full-area car test is admitted, and receiver firmware and installed V1 remain unchanged.

Two native `calibrationJ29` rectangle fixtures select mode0 and surface0 for both clear and draw. Two accepted `Display_Testpicture` color/rectangle fixtures also select mode0; execution stops before display initialization. These parameterized drawing commands therefore do not provide a HUD destination in the tested path. Static follow-through finds `imgpos` delegates to `imgview`, whose accepted path likewise initializes mode0; `shell` dispatches ordinary commands back through the same registered-command lookup. None is an independently demonstrated windshield artwork interface. These checks use no vehicle, persistent calibration or firmware writes.


## Capture exclusions checked on 1 December

A DNS parser validates all460 multicast-DNS datagrams to their exact record boundaries. Their record types are address, pointer, text, service and NSEC, with head-unit/CarPlay discovery names. Twenty-three happened to satisfy the earlier loose SOME/IP header check; they are now excluded, correcting the framed-message count from130,880 to130,857. The no-B009-UDP observation is unchanged. The2,167 eight-byte multicast messages remain a separately identified flow; an AUTOSAR network-management interpretation is only a hypothesis until its vehicle-specific mapping is established.

The one capture previously rejected for a TCP gap now retains its24 unaffected or contiguous-prefix streams. The missing interval is2,920 bytes; data beyond it is not joined across the gap. No B009 message appears in recovered streams. Both previously unframed terminal tails begin with B006 method3 resource-upload headers; they lack454 and1,834 bytes respectively. Their missing contents are not reconstructed or treated as negative evidence.

The three captured UDP B011 method14 commands match the native head-unit `requestReceiptRequestInstrument` method selection (0x27d45b4, method14 and fire-and-forget kind1). That identity is static native-code evidence, not a new drawing transaction. Captured B530/1001 notifications and the short multicast body have not been assigned invented HUD semantics. No new external full-area binding has been demonstrated.

Four sequential open-command-close diagnostic fixtures now execute through the exact008 outer parser with initialized mode1 unchanged. They cover FE60/FE61, FE80/FE81 and both mixed pairs. The inner parser expects FE60 open/close and FE61 command, while the outer branch forwards FE80/FE81. All four sequences leave the command session closed and never reach command lookup. Logging and reply delivery are intercepted; this is bounded native parsing evidence, not network admission or a claim about every runtime mode. The earlier direct-inner-parser performance-image rejection remains a separate result.

## Advertised picture-position controls: external emulator trial

A fresh uninstrumented paired008 boot accepts four picture-position cases: both advertised type30 slots, with150×36 and408×132 performance bitmaps. The control payload uses the previously native-verified serializer shape, center204/66 and orientation0. These coordinates are synthetic; their physical units and output association are not inferred. The full-size upload exceeds this profile's advertised bitmap limit and remains an offline diagnostic only.

All56 request/reply transactions complete, including absent picture references, graph withdrawal, resource removal and verified resource absence; client and120-second boot exit zero. The four held HUD captures are pixel-identical and show factory guidance rather than the performance artwork. Factory startup/withdrawal states change across the baseline and final capture, so pixel-identical whole-display restoration is not claimed. This is not a ready car test or proof that every type30 scenario is exhausted. Follow-through must establish how the accepted controls are stored and consumed. No receiver code, installed V1 file or vehicle connection changed.

A second120-second boot adds read-only native observations. Ten type30 conversions/notifications retain the exact picture ID and center coordinates, then retain absent IDs on withdrawal. All ten model-change snapshots show the same17 registered listeners, for types3,7,10,13,15,17,27,29,33,34,37,40,49; none selects type30. Native dispatcher0x2c1b30 calls only matching type entries. Thus this tested accepted-control path has no registered drawing consumer. The initial probe's separate center-pointer interpretation was incorrect; corrected coordinates come directly from its retained32-byte model snapshots at offset20. No target memory was changed. This finite subscription observation is not proof that all future registrations are impossible.

## Branch and tunnel picture consumers

An uninstrumented150-second paired008 boot exercises advertised branch type3 and tunnel type13 model slots with150×36 and408×132 performance bitmap resources. The native-verified high-guidance payload replaces the detailed model in the ordinary Guidance graph. All72 transactions complete, including withdrawal, deletion and verified absence; client and boot exit zero. All four held HUD frames are pixel-identical and show the factory right-turn arrow, not the performance pixels. The source408×132 exceeds the advertised bitmap maximum and remains offline only. The synthetic maneuver context is not exhaustive phase coverage.

Static follow-through identifies the common detailed-model selector0x2b68ce and picture-presence evaluator0x2b6916. The latter reads picture IDs at offsets0x10,0x38,0x14,0x70,0x14 for model types3,7,10,13,49 respectively, then records only whether the ID is absent at aggregator offset0x7c. Stage calculation0x2b6220 reads that flag when considering detailed stages. Runtime observation is required to distinguish failed selection from later rendering restrictions; these static reads alone do not prove a bitmap draw.


## Selected picture confirmed in the running receiver

A second150-second paired008 run observes the branch/tunnel selector with read-only hardware breakpoints. All four uploaded-picture cases select the expected advertised model and picture ID; the presence evaluator returns1. All four withdrawal cases retain the selected model, read the absent picture ID and return0. The pre-withdrawal aggregator snapshots retain stage13 and the preceding picture-present flag. This establishes successful detailed-model selection in these cases, not a bitmap draw or continuous stage trace. All72 transactions complete and both processes exit zero. The remaining failure is downstream of selecting the uploaded picture.

A separate uninstrumented150-second boot tests advertised roundabout type10 with both drive-direction values and150×36/408×132 resources. All72 transactions and cleanup checks succeed. All four held HUD captures are pixel-identical, including comparison with the branch trial's factory-arrow frame. These synthetic cases do not show performance artwork and do not exhaust every maneuver context. The larger upload remains offline only.

The advertised warning-event model37 is not another arbitrary-picture field: the retained native serializer inventory identifies its final field as a bounded predefined event enum. The different TrafficInfoEvent variant carries an EventIconID but is not advertised in the retained Supra profile. This distinction prevents treating a common-library resource field as an available windshield interface.

## Other bounded checks on 1 December

Five exact008 runtime diagnostic handlers for services23,28,2E,2F and3D execute as unimplemented logging stubs. Synthetic request markers remain unchanged; only logging is substituted. This excludes a working data-write operation in those specific runtime handlers. It does not characterize bootloaders, other processors or every diagnostic service, and no vehicle write was attempted.

The expanded retained-nested-archive text search covers108 distinct archives and1,514 unique text contents, with no read errors. Its artwork/provider/PiP/drawing terms match271 contents, substantially including our own archived notes and code. Such self-references are not new independent interface evidence. The scan has explicit extension, member-size and recursion limits; proprietary binary contents are not semantically exhausted.

Upstream checks find HMIEmu still at the local4323d0b snapshot. The [BMW-iDrive6-CarPlay-HUD example](https://github.com/ftojke/BMW-iDrive6-CarPlay-HUD/blob/main/README.md) supplies navigation semantics and reports G30 testing. Supra-iDrive6-Android-Auto's [HUDTerminal source](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/blob/84201d07a8a7c33e7a9e11385dd638ebc1a316e9/milestone-7/src/cluster/hud_terminal.cpp) implements the MOST6WA route; [issue255](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/issues/255) explicitly separates that work from unchanged J29 support. These are not demonstrated custom full-area Supra windshield implementations. No new full-area car test follows from these checks; installed V1 and receiver firmware remain unchanged.


## Maneuver-direction coverage with an uploaded roundabout picture

An external emulator sequence supplies the same accepted150×36 performance bitmap to advertised roundabout model10 while stepping all59 accepted description direction values0..58. It captures each after1.5seconds. All82 request/reply transactions succeed, including graph withdrawal, resource deletion and verified absence; cleanup reports no errors. The59 HUD frames contain55 distinct pixel images, visibly selecting factory arrows, roundabouts, junction/toll symbols or no symbol. None visibly renders the performance artwork. Startup animation contributes to some early-frame differences, so55 is not asserted to be the number of distinct factory symbols.

This closes the single-direction limitation for this one fixed roundabout graph, distance and phase. It does not establish all combinations as factory-valid or exhaust timing/state combinations. The experiment makes no target memory or firmware changes and does not qualify as the requested full-area car test.


## Sequential display-mode hypothesis

Four native display-initializer sequences test whether initializing the HUD first causes a later generic drawing command to inherit that destination:1→0,1→2,0→1 and1→1→0. State flags persist across calls. The1→0 sequences invoke HUD teardown, clear its active flag and select the LVDS/IPU1 driver. Repeated1 retains the existing HUD initialization, but a subsequent0 still switches. Therefore the tested successful initialization sequence does not redirect mode0 coordinate drawing to HUD mode1. Driver setup/teardown, synchronization and logging are substituted; dispatch and flag changes execute unchanged008 instructions. External diagnostic admission and physical drawing are not claimed.

The180-second direction-sweep boot subsequently exits zero, matching the client exit zero. Its raw records,59 held HUD captures, comparison contact sheet, cleanup evidence and the preceding branch-consumer/roundabout/diagnostic/archive checks are saved in the private Selected-Picture-and-Direction-Proof bundle. The full-area performance HUD remains unproved; this report does not claim every conceivable implementation or unknown interface has been exhausted.


## Five-model direction matrix

The direction sweep now covers branch3, intersection7, roundabout10, tunnel13 and destination49:59 direction values per model,295 held HUD captures across five fresh paired008 boots. The four added runs use the actually advertised last model slot and150×36 bitmap allocation, each with82 successful transactions and no reported cleanup error. The final resource checks report absence. These are external loopback requests to the unchanged receiver code, with no debugger attached.

For directions2..58, the branch, intersection, tunnel and destination HUD frames match one another pixel-for-pixel. Their differences from the roundabout run at16..23 are factory roundabout-symbol variations; the first two captures also contain startup/transition differences. No held capture visibly contains the performance artwork. Thus changing the advertised detailed model and description direction did not expose a custom windshield picture consumer in this fixed phase/distance experiment.

Coverage is finite: one maneuver-type selection per model, one graph/distance context, short fixed dwell and the lab's existing boot/driver stand-ins. The matrix is not proof of every possible state sequence, every physical-car behavior or an unknown external interface. It provides no qualified full-area custom-HUD car test. The acceptance requirement remains unchanged.


## Corrected external guidance-stage transition

The earlier picture trials did not establish stage14 coverage. In the observed aggregator, stage calculation subtracts field+0x40 from field+0x38:553−69=484, above the final70 threshold. Live updates to distance model29 alone leave those cached fields unchanged. Native follow-through shows model17 updates field+0x38, while a maneuver-description refresh follows0x2b6866→0x2b68a8 and reloads field+0x40 from the referenced distance model. These offsets describe measured implementation fields; their physical semantics are not inferred from the subtraction alone.

A corrected external sequence updates model29 and then resends its referencing description15. Read-only observations in the paired008 emulator now show stage14 with field pairs553/484,553/500,553/552,553/553 and553/554, after observing stage13 at553/69. This proves the external transition without changing receiver memory. The observer pauses execution and affects timing; the original distance-only run's report has also been corrected to acknowledge its observer.

The corrected intersection7 trial supplies both150×36 and408×132 performance bitmaps, completes66 acknowledged transactions, and removes each resource with verified absence. Client and150-second boot exit zero; cleanup records no errors. All12 held HUD captures are pixel-identical and show the factory arrow rather than performance artwork. Stage observations cover the first size; the second uses the same external sequence and is not represented as an independently sampled continuous stage trace. The oversized resource remains offline only.

A normal-boot snapshot resolves all ten current common navigation-stage consumers, including five HUD variants. Five native executions of their common stage callback store stage10..14 and map them to graphics levels0,1,2,3,3, with no intercepted calls reached. The serialized statechart entries for stage13/eventCD and stage14/eventCE also have identical guards, state changes, emitted events and actions. This explains why reaching14 need not change the graphics level; it does not establish equivalence of every rendering path or all future registrations.

This corrects a specific coverage gap. It does not provide the required full-area performance HUD or a qualified car test. Firmware and installed V1 remain unchanged.


## Detailed-picture path compared with a working bitmap consumer

Four additional uninstrumented100-second boots exercise branch3, roundabout10, tunnel13 and destination49 using the corrected distance484 plus description-refresh sequence, with both150×36 and408×132 sources. Each completes46 transactions and verified resource removal, with zero client/boot exits and no cleanup errors. All eight held HUD captures exactly match the intersection7 factory-arrow frame. Stage14 is inherited from the proved sequence; these four runs do not independently sample internal stage. An initial85-second boot request was rejected by the runner's minimum-duration check before any requests; that failure is retained separately.

A subsequent120-second boot uses a150×36 performance bitmap first in intersection7 at the corrected stage, then in the known working road-image profile without replacing its bytes. Read-only hardware breakpoints observe picture-presence1 in the detailed-model interval and stage14 at withdrawal. The watched road-layout and RLE-decoder entries are first reached during the subsequent road setup, twice each. The road capture visibly contains the performance graphic; the preceding detailed-picture capture contains only the factory arrow. Thus this comparison controls for a broken upload, corrupt artwork or wholly nonfunctional bitmap decoder. It does not prove there are no other decoding paths. All42 transactions and cleanup checks succeed, and client/boot exit zero. The final frame differs from the startup baseline, so pixel-identical whole-display restoration is not claimed.

Sixteen exact008 native fixtures also execute the aggregator publication routine with varied flags. Its13 observed signal IDs carry scalar fields or guidance stage, not the selected detailed-model identity. Publication delivery and logging are intercepted; downstream consumers could still query state independently. The retained runtime subscription table identifies three direct dispatcher callbacks for those signals, plus statechart-event subscriptions. Further consumer tracing follows these actual registrations rather than treating a non-absent picture ID as a draw command.


The two additional direct dispatcher tables resolve to existing road and distance widgets in the cluster and HUD; the normal100-second boot and probe exit zero. Twelve exact native callback cases show the relevant boolean publications change road-node visibility or cluster-distance flags; the HUD distance callback ignores those two signals. No intercepted calls are reached in these callback fixtures.

Thirty registered statechart events from the13 publication signals, followed by eight previously identified deferred events, execute in270 seeded state-engine steps. They return40 distinct actions. Eighty native scalar action fixtures execute their queue and visibility stores; publication delivery, scheduling, animation start and the documented scalar getter remain support boundaries. The sole observed data publication is0x126, the local PiP capture-control signal, not the independent destination0x1ee. This is bounded seeded-state evidence, not a complete state-space closure.

The0x126 subscriber is followed through its unchanged native callback and capture-control implementation. In three synthetic fixtures,0 stops capture and publishes status0x121;1 calls the native start and two getters, publishes their sentinel values on0x120/0x11e and status1 on0x121;2 produces no publication. Logging and delivery are intercepted and the capture-thread-created flag is preset, so actual hardware capture and external admission are not claimed. No destination0x1ee publication occurs in this chain. The next downstream boundary is the registered consumer of0x11e/0x120.

The capture publications0x11e/0x120 now resolve through their normal-boot three-slot dispatcher table: only slot0 is registered, to the existing PiPNavi widget; the other two slots are empty. The100-second boot and read-only probe exit zero. Two native callback fixtures, including the actual vtable signal getters, copy three-word inputs into the existing widget arrays at+0x1c/+0x2c and set its dirty flag. No intercepted calls are reached. Combined with the previously observed cluster parent of this PiPNavi instance, this closes the tested capture-control chain back to that existing cluster widget. It does not establish a new windshield attachment, execute its renderer or exclude later registrations in other states.

The adjacent Video_Control callback is also bounded:14 native fixtures cover its selector0..6 with enable0/1. Slots1..5 pass five fixed embedded IVF/VP80 sources to playback, each with1280×480 headers;0 and6 do not call playback. Allocation/free and logging are modeled and playback is intercepted after recording its exact source/length. This tests the native source selection, not video decoding or external selector admission. No uploaded resource is selected by these cases.

A follow-up on the still-unmapped captured B530/8002 notifications finds no B530 Thumb MOVW instruction in the scanned main image. Two raw32-bit literal matches across decoded segments do not establish a service: the main-image big-endian match overlaps a little-endian function pointer0x1e30b5, and the flash match occurs in a regular numeric sequence of unclassified purpose. These are bounded search results, not a complete registration inventory or proof that B530 is unsupported. No upload/selection command or justified car test follows from those matches.

## Current impasse audit — 1 December

Three consecutive goal turns failed to identify a further concrete experiment that advances the required external full-area binding. Completed emulator runs are terminal, the worktree is clean before this note, and the retained results do not prove custom408×132 windshield output or its cleanup. The goal is incomplete and blocked on new interface evidence, not declared impossible: a demonstrated stock command or factory trace connecting supplied content to that renderer would change the next action. Repeating factory patterns, accepted uploads, narrow-road rendering or internally forced selection would not satisfy this boundary. No receiver modification, V1 modification or vehicle operation is proposed. The existing firmware and archives need not be supplied again.

## Resumed: initialized-state and real-dispatch gap

The prior impasse did not establish exhaustion. Three concrete limits remain: synthetic state/timer fixtures, incomplete cross-service/timing replay, and bounded indirect-caller inventories. The initialized-state gap is now being tested first rather than treating those limits as blanket negative results.

A read-only dump from a fresh normal008 boot preserves87,687,168 bytes of application RAM, with code identity checked. The first monitor dump rejected an unquoted filename; a corrected dump succeeded in the same boot, which exited zero. Repeating the30 publication-root sequences and eight deferred events against this snapshot produces19 distinct actions across270 steps,14 absent from the previous zero-filled fixture's40-action result. The input events remain synthetic and actions in this comparison are returned rather than executed. This demonstrates sensitivity to initialized state, not a new external renderer interface.

Nineteen resulting action fixtures execute against the snapshot. They update existing visibility/queue state and produce no intercepted data publications; scheduling, animation and the explicitly recorded getter remain support boundaries. A subsequent native enqueue/dispatcher experiment removes that getter substitution and follows action-generated queue work. Twenty-eight of30 root cases return; stage13/14 events reach an unmodeled thread-context read at0x13ce8 after seven actions and stop. Those two cases are incomplete, not negative rendering evidence. A full paired-emulator external-input dispatch trace is therefore the next test, preserving actual task execution rather than guessing the thread context.

The full emulator trace now records101 native queued event dispatches and131 action calls across110 distinct function entries while the corrected external detailed-image/road-control sequence runs. Actual event processing, action dispatch and task scheduling execute in the paired emulator; no scalar getter or scheduling substitute is added by the observer. Hardware breakpoint pauses still affect timing. The first client failed before sending requests because its evidence-directory environment was missing; a corrected client in the same boot completes42 transactions, reports no cleanup errors and exits zero. The boot exits zero. The observer retains its trace but exits1 when the boot closes its debugger connection at the time limit; this is explicitly retained rather than labeled a wholly clean runner exit.

The held detailed-image HUD frame matches the previous factory-arrow result exactly; the same-bitmap road control and cleared frame also match their preceding counterparts. No destination callback is observed in the watched interval. The trace therefore supplies actual asynchronous action coverage for this external sequence, but does not prove full-area custom rendering or every timing/state combination. Action function entries are mapped to all matching table IDs rather than assuming a unique ID from a shared entry point. The objective remains active; V1 and receiver firmware are unchanged.

## Timed cross-service navigation replay and mapped publishers

A fresh150-second paired boot replays16 captured startup requests followed by the captured navigation cycle's64 Guidance and12 List requests. Both phases preserve recorded relative due times and cross-stream ordering; they remain two separately captured phases, not a continuous original vehicle boot. A live DisplaySink subscription answers actual requests instead of replaying two stale captured completion messages. All92 transactions receive successful matching replies, client/boot exit zero, and no debugger is attached. Maximum measured send lateness is0.421seconds because reply handling and frame capture add delay; exact original network timing is not claimed. Other-ECU traffic, absent CAN captures and unclassified multicast are explicitly excluded.

The only negotiated sink is cluster1 at460×237. Nineteen held HUD captures contain six distinct frames; an inspected middle frame shows normal speed, road name, maneuver arrow and distance. This is a replay/selection test, not a custom performance-artwork rendering claim. Including the previously omitted12 List requests does not select a windshield video sink in this sequence.

The607 previously pattern-classified publication sites obtain local signal IDs through native lookup0x3fdc66. Its exact244-entry static table at0xb1da24 is now executed for all244 distinct source IDs, plus three absent-input controls, without intercepted calls. Every mapped result matches the table; local outputs range1..282 and exclude destination0x1ee. This closes that specific lookup as a source of0x1ee, not all possible indirect publication mechanisms or external input admission. A separate aligned pointer search in the main image and the retained initialized RAM finds no stored pointer to sink setter0x2b8b9e and finds the known destination callback registration. Computed pointers and other runtime states remain outside that search.


## Combined external widgets: road, voice and table

A fresh bounded150-second paired008 boot tests simultaneous Guidance and List content through loopback external requests. All61 transactions succeed:34 Guidance and27 List. The150×36 uploaded performance bitmap appears in the normal road strip. Selecting voice replaces it with the factory microphone and uploaded “RPM 4250 SIM” text; selecting the table replaces it with three rows of that text and uploaded28×28 icons. Refreshing the Guidance graph while the table owns the display leaves the same table frame. Hiding List restores a pixel-identical copy of the earlier road frame. These observed ownership transitions do not provide independently composable regions spanning the408×132 grid area. They are one bounded sequence, not an exhaustive list of every widget combination.

Withdrawal removes visible custom content; all three resources are deleted and their absence verified, with no cleanup errors. The cleared whole-HUD frame differs from startup by2,443 pixels, so pixel-identical whole-display restoration is not claimed. The client and boot exit zero. The serialized scene-region inventory is retained separately and explicitly excludes runtime sizing and3D projection from its static bounds. This experiment does not qualify a full-area car test. V1 and receiver firmware remain unchanged; the goal remains active.


## Direction sweep after corrected distance refresh

The59-direction roundabout sweep is repeated using distance484 followed by a maneuver-description refresh for every direction, matching the sequence previously shown to reach stage14. This run does not attach a debugger, so the stage is inferred from that prior native/runtime comparison rather than measured continuously. All83 transactions succeed; all59 held frames are retained; withdrawal and resource-absence verification report no cleanup errors. Fifty-seven frames are pixel-identical to their earlier-phase counterparts. The two differing frames show no maneuver graphic and a factory straight arrow respectively; neither shows the uploaded performance bitmap. This closes the phase/direction combination gap for this one roundabout graph, not every graph or timing sequence.

The first client exits1 before its first request because its child environment lacks the evidence path. The launcher is corrected and a manual retry on the same180-second boot exits zero; the boot also exits zero. This failure remains recorded explicitly. No firmware or V1 changes occur, and no full-area car test is qualified.


## Corrected-stage sweeps for the other picture-bearing models

Four fresh150-second boots exercise branch3, intersection7, tunnel13 and destination49 across59 description-direction values each, using distance484 followed by description refresh. Each client performs83 successful transactions, verifies uploaded-resource absence at cleanup, and exits zero with its boot. The236 retained HUD frames include219 exact pixel matches with the earlier-phase captures. All17 differing frames show blank/startup/welcome-line states rather than performance artwork. This exposes a readiness limit: waiting for any fresh HUD frame after30 seconds can still overlap startup animations. A separate delayed-start retry is required for the initial directions before treating those cases as settled-display observations. Stage14 remains inferred from the earlier native/runtime sequence, not continuously observed in these uninstrumented runs.

## Asset-vector startup path with captured RAM

A follow-up exact-address scan initially omitted the two-byte entry veneer at0x193f24 before setter0x193f26. The caller at0x1829d4 obtains its vector through0x17d2c6. These addresses and the two source kinds were already identified in prior synthetic work; this pass does not claim a new external interface. Executing the getter, vector builder, setter and publisher against the normal-boot RAM snapshot confirms two concrete startup records: a memory-package source and an existing main-package stream. Four publications deliver their names, sources, kinds and count to the asset dispatcher. Only one24-byte allocation, a metadata helper and publication delivery are substituted. No runtime injection or new external resource attachment is demonstrated.

The screenshots' white current-speed digits and unit belong to the receiver's factory HUD scene, as do its design-line and welcome-line meshes. This test runner supplies ignition/wake traffic without the separate vehicle-speed message. The displayed zero therefore is not live vehicle telemetry or a performance-HUD value. Startup-line frames are distinguished from settled output; this scene inventory alone does not classify every possible renderer artifact.


A separate180-second boot waits60 seconds before any application request, then repeats directions0–8 for each of the four models. The boot and all four clients exit zero. All132 transactions succeed and each client reports no cleanup errors after deleting and verifying absence of its uploaded resource. All36 held frames exactly match the corresponding prior corrected-stage roundabout frame, displaying the ordinary factory arrows or no maneuver arrow; no performance bitmap appears. This delayed-start retry closes the observed startup overlap for those initial cases. It does not establish all possible maneuver graphs, timing combinations or unseen interfaces.


## Valid vehicle-speed input and exact cleanup

A fresh paired008 boot waits60 seconds before testing the detailed intersection graph with synthetic CAN speeds0,40 and80 km/h. All118 external transactions succeed;3,554 loopback speed frames are sent without feeder errors. The factory speed display reads0,41 and81 respectively, then returns to0. At every speed the detailed graph shows the factory arrow, while the identical uploaded150×36 performance bitmap renders in the road-strip positive control. The compared right-side rectangle is identical across speeds for each respective rendering mode. This excludes zero speed as the gating cause for this particular graph, not every guidance state or route.

Resource deletion and absence verification succeed without cleanup errors. After restoring zero speed, the entire HUD frame is pixel-identical to the baseline (zero differing pixels). Client and boot exit zero. Receiver firmware and V1 remain unchanged. No full-area custom rendering or qualified full-area car test is established.


## External guidance-state traversal

A fresh180-second paired008 boot waits60 seconds, uploads the same performance bitmap, selects detailed intersection7 and refreshes distance484. The client then traverses states2→3→1→2→4→8→7→2→6→0→1→5→0, checking each transition against the previously traced factory sender filter. This covers all nine enum values through one path, not every transition or complete factory semantic context. The active maneuver reference remains fixed. Thirteen held frames form six pixel-distinct groups: factory arrows, loading rings or cleared maneuver graphics. None displays the uploaded bitmap in the detailed area. The subsequent road-strip positive control renders the same uploaded artwork.

All55 transactions succeed. Resource absence is verified after deletion, no cleanup errors are reported, and the restored whole HUD matches baseline with zero differing pixels. Client and boot exit zero. This closes this particular guidance-state traversal as a missing selector; it does not prove all possible graphs or external interfaces exhausted. V1 and receiver firmware are unchanged; full-area rendering and the corresponding car test remain unproven.


## Resumed: actual coding versus active user profile

The prior coding dependency fixture passed the coding-allowed profile directly into the publisher. A new100-second boot reads the actual three coding-area pointers and128 bytes from each, active profile and publication. All copied coding bytes match the current emulator setup image. The original008 native functions reproduce the observed publication exactly when given the active profile. Passing the coding-allowed profile instead differs by bit7. Thus the fixture is useful for allowed capabilities but must not be treated as the active runtime selection. The reader and boot exit zero; debugger observation briefly pauses execution but writes no state.

Repeating3,072 single-bit cases around the actual emulator coding gives18 affecting cases, versus19 around the earlier synthetic baseline; the difference includes an OR dependency already visible in native instructions. The actual baseline does not expose a new full-area renderer. Its bit7 difference feeds the one-shot data callback0x2ca502, signal0x1a3, and statechart LdmInfoHUD enable/disable events. This distinction is specific to the data-signal namespace.

The active-profile input is traced through storage0x3fd8 and setter0x10269f4 to payload decoder0x10d5e4c. A callback address constructed by wrapper0x1101548, stored at table0x112be88, connects it to communication descriptor12 at0x115bd90 (callback index64 in the table beginning0x112bd88). This supplies a concrete indirect-reference continuation. Its external message mapping is not yet established; internal message index0x46 and fault identifier0x169 are not asserted as CAN identifiers. No frame based on those guesses is sent, no receiver or V1 change is made, and no full-area car test is admitted.


## External active-profile input identified and confirmed

A bounded isolated-emulator identification run sends800 tagged CAN frames before observing the exact tag from ID0x321 at native setter0x10269f4, returning from decoder0x10d5e4c. The tag includes bit30, which the downstream profile reader treats as ignore-selection. Other message effects during discovery are uncontrolled; this run alone is not a rendering comparison or car recipe. The probe and180-second boot exit zero without probe errors.

A fresh boot then sends only CAN0x321 profile input0x7e01, changes it to0xfe01, and restores0x7e01. Read-only observations confirm active profile0xfcabf3→0x1fcabf3→0xfcabf3 and publication0x1057d→0x105fd→0x1057d. Eighty SOME/IP transactions succeed; cleanup removes the resource and the final whole HUD matches baseline exactly. The first detailed-image frame shows factory adjustment brackets, the second a factory arrow, so their difference is confounded by adjustment timing. The first three input fields were fixed at16; restoration of arbitrary vehicle adjustment settings is not established.

A separate180-second boot sends the enabled profile from its first available emulator port. Runtime reads confirm0x1fcabf3 and0x105fd. The detailed-image frame contains only the factory outline; the same-resource road control renders the performance bitmap. All42 transactions succeed, resource cleanup reports no errors, and final/baseline pixels match exactly. The startup callback breakpoint is not hit in its65-second observation window, so coverage of that one-shot callback remains unproved. Client, observer and boot exit zero.

These tests establish an external active-profile route without modifying the receiver application or V1. They do not establish full-area custom content, arbitrary settings cleanup in a vehicle, or a qualified car test. The callback-observation limitation is retained rather than converted into evidence that the callback cannot run.


## External profile callback delivery verified

A fresh150-second paired008 boot checks the loaded instruction bytes before placing two-byte hardware breakpoints after25 seconds. Four externally supplied loopback CAN0x321 values (0x7601,0x7e01,0xfe01,0x7e01) each reach the profile receiver, navigation callback and callback0x2ca502 with signal4. At its publication call0x2ca52c, signal0x1a3 carries bytes0,0,1,0 respectively. The observer records16 hits without errors; the boot exits zero. This closes the earlier missed-breakpoint observation gap and demonstrates delivery of the enable selector. It does not demonstrate custom artwork binding or full-area rendering.

A separate180-second paired boot records177 queued event dispatches,206 action calls,10 picture-presence hits and two profile publications while the same performance bitmap is selected. All80 transactions succeed, client and boot exit zero, resource cleanup reports no errors, and the restored entire HUD has zero differing pixels from baseline. The enabled detailed-image frame still shows the factory arrow; there is no observed destination-callback hit. The enable publication is observed but the queued-event trace contains only the disable event, leaving direct state-engine dispatch versus filtering unresolved. A follow-up observes the engine entry itself. Goal status is active and incomplete. V1 and receiver application code remain unchanged; all inputs are confined to the local emulator.


The follow-up150-second boot observes the state-engine entry directly during the four external profile values. It records the actual0x3f3 enable event and0x3f2 disable event, closing the dispatch uncertainty from the preceding queued-entry trace. The observer reports no errors and the boot exits zero. These inputs therefore reach both publication and state-engine delivery. This result is limited to selector delivery: it supplies no new image binding, full-area custom output or qualified car test, and does not establish universal avenue exhaustion.


## Provider setter reference follow-through

The main-image immediate-branch and bounded MOVW/MOVT scan finds one direct call to the widget-provider setter, at0x20f088, inside a widget-specific wrapper. Its native body delegates to the base setter and continues widget setup. The full-area TestBmp vtable selects the base setter at offset0x14. A separate indirect-call pattern scan includes the previously observed startup call0x3183ec, which reads the provider from loader state. It also returns730 Thumb and132 ARM untyped offset0x14 candidates. These counts include unrelated methods and are not an external-interface inventory, proof of reachability, or evidence of exhaustion. No new external full-area binding or car test follows from this pass. The missing external artwork attachment remains unresolved; no firmware, installed V1 or vehicle changes occurred.


## Captured gateway service identities reconciled

The retained head-unit CommonAPI service mapping identifies B530 as ControllerElements on the gateway and5534 as ComfortFunction on the gateway. The separate UDP configuration maps B530 to the captured head-unit port. All46 retained B530 messages are gateway-to-head-unit notifications on method8002; the100 messages for5534 comprise40 method7 requests,40 replies and20 method8005 notifications between those endpoints. This is service-identity and endpoint evidence, not a payload decoder or proof of downstream HMI behavior. These captures do not justify injecting the messages directly into the display receiver as an undocumented artwork interface. The12 multicast1001 notifications remain unmapped by this particular CommonAPI configuration. No new full-area binding, emulator rendering proof or car test is established. V1 and receiver firmware remain unchanged.


## Impasse after selector delivery and provider follow-through

The provider-reference pass, gateway-service reconciliation and upstream interface review leave the same missing external artwork attachment. The upstream Supra family documentation still lists HUD picture-in-picture selection as unverified; it supplies no full-area custom-image command. The present audit identifies no further evidence-backed experiment that advances the requested binding. Process inspection finds no running emulator to await; completed test results remain terminal. This is an incomplete-goal impasse, not proof that all possible interfaces or states are exhausted and not a claim that the objective is impossible.

Full408×132 custom output and its exact car test remain unproved. Narrow-widget rendering, successful uploads, profile delivery and zero-pixel cleanup of that narrower sequence do not satisfy them. The next useful external evidence would be a receiver-specific interface contract or independently working stock full-area custom-content trace/example. The firmware and archives already held do not need to be supplied again. Receiver application and installed V1 are unchanged, and no vehicle operation occurred in these follow-ups.


## Resumed external diagnostic/display coexistence experiment

The owner resumed work on December 1. The preceding impasse is historical; it was not proof of avenue exhaustion. A new bounded experiment tests whether full-area diagnostic mode changes selection of an externally uploaded RIC bitmap. The first transport preflight obtains real A102 STOP and tester-present replies through the emulator CAN connector, with no debugger or injected receiver state.

A fresh paired boot runs the known detailed-image and road-strip positive controls, starts the factory grid through the external diagnostic interface, repeats the same controls, then stops the grid. All84 SOME/IP transactions succeed. Grid activation and both STOP requests receive positive native acknowledgements. The factory grid fills the408×132 rectangle. Under grid mode, both active custom selections produce a blank HUD; withdrawing and deleting the custom resource restores the grid exactly. The normal-mode road control renders the same150×36 performance artwork. Create/capability response packets match between modes. Thus this tested coexistence sequence does not enlarge or redirect the uploaded bitmap.

Resource absence verification succeeds in both clients with no cleanup errors. Final whole-HUD output matches the initial baseline pixel for pixel. The runner deliberately terminates the emulator after cleanup; its process termination is not reported as a natural zero exit. The pinned FP008 application-image hash still matches. Receiver application and installed V1 remain unchanged; this experiment uses only loopback CAN and SOME/IP. Pre-existing emulator stand-ins remain part of the setup.

The reverse-order follow-up holds the known custom road artwork selected, starts the grid, then issues STOP while the resource remains selected. The grid replaces the narrow artwork; STOP restores precisely the same artwork and factory baseline (zero changed pixels between the held before/after frames). The client then withdraws, deletes/verifies absence, and releases; whole-HUD cleanup again has zero changed pixels. All42 application transactions succeed, with no client cleanup errors. Both bounded experiment runners exit zero and deliberately stop their emulator processes after cleanup.

Together these tests demonstrate order-dependent display suppression and exact restoration, not resource rebinding. They close this particular factory-mode coexistence hypothesis through126 successful application transactions and acknowledged external diagnostic controls. They do not establish universal exhaustion or a qualified full-area custom car test. The goal remains incomplete. Evidence directories: `outputs/hud-fullarea-coexistence-2026-12-01` and `outputs/hud-fullarea-order-2026-12-01`.


## Live full-area resource lookup under external requests

After the owner resumed the goal, a fresh paired008 boot repeated the84-transaction coexistence sequence with read-only hardware breakpoints at the TestBmp callback and its named-resource lookup callsites. Loaded instructions matched the pinned image before installing breakpoints. Six hits were recorded with no observer errors. Grid start delivers control bytes `5c00000001` to the actual TestBmp widget; the widget uses provider0x29ce6c8, calls0x2e9de4 with the fixed grid asset name, receives a descriptor whose recorded width/height fields are408×132, and calls0x2e9dec for the same name. Both STOP controls deliver `0000000002`.

Neither the intervening detailed-image nor road-image selection produces another TestBmp control or named-resource lookup in this observation window. Thus the observed blanking does not correspond to replacing the grid's resource binding in these sequences. This is a live boundary observation, not proof that no other interface exists. The normal custom road positive control remains separate. Debugger pauses can affect timing. All84 application transactions and diagnostic acknowledgements succeed; resource deletion/absence checks report no errors, and final HUD cleanup is pixel-identical. Receiver application and installed V1 remain unchanged. Goal remains active and incomplete.


## Serialized animation targets and exact008 image fitting

A bounded scan of the hash-checked008 HUD scenes identifies59 serialized0x1101 track records with valid extents, string-table property keys and explicit target paths:22 in HUD2D and37 in HUD3D. The two Scale tracks target only the factory LdmInfo car symbol. The navigation track targets the waiting-ring rotation. None of these59 tracks targets scaling of the road-image consumer, TestBmp, or their parent groups. This closes the identified serialized-animation alternative; it does not enumerate dynamically created tracks, arbitrary runtime setters, or physical projection.

The image-fit routine was independently relocated from the older004 fixture to exact008 entry0x257ba0 using a unique16-byte prefix and inspection of the native function and calls. Ten cases execute its native fit branches with only the vector constructor and graphics scale setter intercepted. A150×36 source against a408×132 rectangle remains at scale1; oversized sources are reduced to fit. These are synthetic rectangles, not externally changed geometry or rendered full-area proof. The exact008 scale-setter reference scan returns14 Thumb and8 ARM immediate candidates, requiring code/data and consumer classification; those counts do not prove reachability or exhaustion. No receiver or V1 changes occurred. The goal remains active and incomplete.


## Runtime scale consumers with custom-content controls

All22 immediate-call candidates independently decode as calls to the exact008 scale setter. Argument preparation identifies seven unit resets, the bounded image-fit call, six widget-derived calculations and eight serialized-scene/property consumers. The classification does not establish external reachability or cover all indirect calls.

A fresh160-second paired008 run observes the actual ARM setter with a four-byte hardware breakpoint after verifying its loaded instructions. It exercises the existing external road, voice and table sequence. Seven scale calls are recorded without observer errors: heading/row image nodes receive1×1, and `hud_KiListList_Scollbar_Handle` receives1×12.285715. The larger scale belongs to the scrollbar, not a custom-image canvas. The road performance image and table content remain in their previously observed narrow/popup areas. No full-area result is claimed.

All61 application transactions succeed; resource absence checks and cleanup report no errors. Both the entire HUD and cluster frames match their baselines exactly after cleanup. Client, boot runner and underlying bounded boot exit zero. Debugger pauses can affect timing; this covers only the exercised sequence, not every future scale-setter call. Installed V1 and receiver application remain unchanged. The goal is active and incomplete.


## Scale-property construction boundary and live selection

The exact008 RTTI chains identify six absolute/relative X, Y and XY scale-property setters. Corrected vtable-start references locate their constructors in the same internal factory at0x321ae4. This factory resolves an existing scene-node path through its provider, then stores that resolved node in the setter. The immediate reference chain leads through0x32190c; provider installation is called by0x3165ec. These are internal constructors and selectors, not demonstrated external commands or wire schemas.

A fresh paired boot observes0x321ae4 with a four-byte hardware breakpoint after checking loaded instructions. The observation begins after25 seconds and records no calls or observer errors while84 external custom-image transactions and acknowledged factory-grid START/STOP controls run. The normal road control still renders the narrow performance image. Resource cleanup restores the grid exactly, and final whole-HUD output matches baseline with zero differing pixels. This result covers that runtime window only; it does not cover earlier startup construction. The runner intentionally terminates the emulator after cleanup, rather than establishing a natural boot exit.

An attempted earlier-start observation failed because the debugger port was not yet listening. That failure supplies no negative firmware evidence. A separate retry waits for the port and verifies code mapping before arming the breakpoint. Installed V1 and receiver application remain unchanged. Full-area custom rendering and a qualified car test remain unproved; the goal remains active.


The corrected startup retry arms after7.39 seconds and records182 property-factory calls between13.26 and15.37 seconds, including22 HUD2D calls, without observer errors. The HUD targets are list-group visibility, table cursor, navigation waiting ring and LdmInfo nodes; none is the custom road-image canvas or TestBmp node. No further factory calls occur during the external request sequence beginning after60 seconds. This closes the missed startup observation for this factory and boot; it is not a universal inventory of runtime binding mechanisms. All84 application transactions succeed, both clients exit zero, STOP is acknowledged, resource cleanup has no errors, and whole-HUD baseline/cleared plus grid-before/after-resource-cleanup comparisons each have zero differing pixels. The emulator is deliberately terminated after cleanup.


## Road capacity source observed during startup

The exact008 initializer block0x267b30..0x267b6e converts floats at source objects+0x3c/+0x40 into the road consumer's integer capacity pairs at+0x40/+0xbc. Three isolated native cases pass without instruction hooks, including fractional truncation and unequal source dimensions. Synthetic408×132 input demonstrates copying semantics only; it is not an external geometry setter.

A fresh paired boot arms read-only Thumb hardware breakpoints after7.55 seconds and observes both before/after pairs. The cluster instance copies455×46; the previously identified HUD instance (vtable0x5cce34) copies230×36 for both layouts, from initial zero capacities. No further initializer call is observed during the subsequent84 external application requests or acknowledged grid controls. The source-object name read at+8 returns empty and is not used as identity evidence. Independently re-decoding the hash-checked008 HUD scene identifies GS2/GS3 road-name HmiLabelFading2D widgets, each serialized with Width230 and Height36, referenced by the road widget's corresponding properties. Native property callbacks resolve type0xa01 through0x2e1c08 and0x20d0dc and store the resolved source objects at+0x28/+0x34.

Both clients succeed, resource absence checks report no cleanup errors, and final entire HUD and cluster frames match baseline exactly. The factory grid also returns pixel-identically after resource cleanup. The runner intentionally terminates its emulator after cleanup. Receiver application and V1 remain unchanged. This establishes the capacity's initialization mechanism, not an externally writable rectangle, full-area custom rendering, or a qualified car test. Remaining follow-through is the source-widget property admission/binding route; repeating alignment changes would not establish enlargement. Goal remains active and incomplete.


## Exact source-label dimension writers

The first fixed-address watchpoint attempt failed its same-boot identity guard because allocations moved; its85 observations are not attributed to HUD dimension fields. A subsequent bounded39-instruction candidate pass recorded40 observations but did not capture the known source initialization. That pass therefore cannot exclude dimension writes. These limitations are retained in the private evidence.

The HmiLabelFading2D Width/Height type metadata instead identifies the actual property callbacks0x1c93ec and0x1c964e and setters0x20f328 and0x20f35a. Five isolated native nonzero-value cases confirm float storage at+0x3c/+0x40 and dirty-flag OR9, without intercepted instructions. These internal setters accept larger synthetic values; that is not an external command or rendered result.

A fresh paired008 run observes the exact write instructions and matches them to source pointers obtained from the actual HUD initializer in that boot. Among254 total observations, four match those two source labels: each width changes100→230 and height25→36 through the identified scene-property callbacks before19 seconds. No additional write through these setters to either source label occurs during the84 external application transactions beginning after60 seconds. The observer reports no errors. This covers these setters and tested requests, not every possible direct-memory writer, input sequence or stock interface.

All84 transactions succeed, resource absence checks and cleanup report no errors, and the full HUD and cluster each return to baseline with zero differing pixels. The grid-before/after-resource-cleanup comparison also has zero differing pixels. Both clients and the parent runner exit zero; the emulator is deliberately terminated after cleanup. No receiver application or V1 change occurred. The missing external attachment/geometry command remains unproved, and the full-area car test is not admitted. The goal is active and incomplete.


## Label setter caller boundary

All32 retained immediate callsites to the exact width/height setters are independently validated against native instructions. Ten are existing-object property parsers, ten are adapters that retrieve an already-bound object and indexed float, and12 are widget layout width updates. All ten immediate height callsites belong to the first two categories. Thirty native adapter cases run to the original setter entry without intercepted instructions and preserve the pre-bound object while converting the selected value. This does not provide object selection, wire admission, or a newly available external method.

The scope is these immediate callsites, not every indirect caller or possible stock interface. Combined with the completed live writer observations, this route currently supplies no demonstrated external geometry control or full-area custom attachment. There is no additional evidence-backed input to send from this caller pass; repeating the same selection sequence would not advance proof. This is a present implementation gap, not universal avenue exhaustion or proof that stock firmware can never support the objective. V1 and receiver application remain unchanged. No car test is admitted and the full objective remains incomplete.


## Stored-pointer follow-through for label setters

An aligned exact-pointer search checks both Thumb-bit forms of0x20f328 and0x20f35a in the hash-recorded008 main and auxiliary application images and the retained87,687,168-byte initialized RAM snapshot. It finds no stored pointer to either setter. This is limited to those bytes and exact representations: computed pointers, indirect adapters already bound to objects, and other runtime states remain possible. It is not a complete indirect-call proof.

This follow-through supplies no new externally admitted selector, geometry payload or runnable full-area test. The same external attachment gap remains after the preceding caller-boundary pass. No further evidence-backed input has emerged from this path; repeating its existing emulator sequence would duplicate completed observations. The objective remains incomplete, and this is not a claim of universal impossibility or exhaustion. Installed V1 and receiver application remain unchanged.


## Dimension-adapter binding observation

The ten float-vector adapters from the immediate setter-call inventory each resolve to a stored virtual-function slot and RTTI naming HmiLabel2D or HmiLabelFading2D Width/Height property setters. Each corresponding vtable has a literal load in its construction path. The bounded MOVW/MOVT scan alone returned no candidates; the literal-load follow-through identifies the actual sites, so that empty scan is not an absence claim.

A fresh paired008 emulator run verifies executing bytes and arms read-only hardware breakpoints at all ten vtable loads after7.45 seconds. It observes both road-source initializer anchors, including the HUD instance at15.49 seconds, but no hit at any of the ten adapter construction sites during the observed startup interval or84 external custom-resource/selection transactions. This supports only the tested paths and interval; it does not exclude earlier construction, other entry points, reused objects or untested external inputs. It does not supply a new geometry command.

Both clients and parent runner exit zero. Resource cleanup reports no errors, grid STOP is acknowledged, whole HUD and cluster cleanup each have zero differing pixels, and the factory grid is restored exactly after custom-resource removal. The emulator is deliberately terminated after cleanup. Receiver application and installed V1 remain unchanged. Full-area custom output and the corresponding car test remain unproved; the goal remains active.


## Native label-adapter construction contract

Four native fixtures execute the fading-label Width/Height adapter constructors, then their constructed adapters and original dimension setters, for vector indices0 and2. They preserve the supplied widget pointer at+8, store the selected index at+0xc, and subsequently write408 or132 to that synthetic node's dimension. Allocation, TLS, the zero-return setjmp path and four-byte memcpy are substituted; constructors, base construction, adapters and setters execute native instructions. No external selection or renderer execution is claimed.

The constructor pointers at0x54b6d4 and0x54b938 match slot0x2c of the Width/Height property metadata. The generic kind0x37 factory at0x32190c resolves an existing widget and property before invoking that slot at0x321a3c. Its bounded immediate-call scan finds0x321850 in the existing factory dispatcher. This establishes the internal construction contract, not a wire command. Together with the preceding live observation, it yields no newly admitted external resizing input. The custom408×132 goal and car test remain unproved; V1 and receiver application remain unchanged.


## Current impasse after dimension binding follow-through

The external full-area attachment gap persists through the live adapter-construction observation, native factory-contract execution, and current-state revalidation. All local emulator runs are terminal; no QEMU process is live. The worktree was clean at e90c293 before this note. The tested external sequence cleans up exactly but does not create a dimension adapter. Native constructor success requires a synthetic, already-selected widget pointer and does not demonstrate external selection.

No further concrete external input has been identified from this investigation. Repeating these sequences or supplying internal pointers would not advance the required proof. The goal is incomplete and at an impasse pending evidence that supplies an externally reachable attachment or geometry route, such as a working stock transition trace or receiver-specific interface contract. This is not proof of impossibility or universal avenue exhaustion. Existing firmware and archives need not be supplied again. No full-area car test is ready. Installed V1 and receiver application remain unchanged.


## Resumed: captured CCP configuration with detailed custom bitmaps

The owner resumed work beyond label resizing. The selected remaining hypothesis was that a captured CCPInfo configuration enables a detailed-picture consumer that the previous video-only CCP sweep did not exercise. A fresh paired008 boot sends all13 retained, native-roundtripped CCPInfo payload variants with each of150×36 and408×132 uploaded performance bitmaps. Every case reissues the selected detailed model, distance484, maneuver description and application refresh, then holds three seconds. This tests26 external combinations; no debugger or internal state writes are used. Stage14 is inherited from the earlier sequence design, not independently observed in this run.

All215 transactions succeed. For each size, all13 HUD captures exactly match that size's pre-sweep frame. Visual inspection shows the factory right-turn arrow in the150×36 detailed-picture pass and no custom picture in the408×132 pass. The same150×36 asset renders in the road-slot positive control, demonstrating that the upload and ordinary bitmap consumer work. This is a negative result for this captured-configuration combination, not a universal exclusion of full-area routes.

The runner restores captured CCP case0, the explicitly established starting checkpoint; this is not a claim of restoring an unknown pre-session CCP value. Guidance withdrawal and resource absence checks pass with no cleanup errors. Both entire display frames match that checkpoint with zero differing pixels. Client and runner return zero; the emulator receives SIGTERM after the completed200-second run and exits zero. Receiver application and installedV1 are unchanged. Full-area custom rendering remains unproved and no full-area car test is ready.


## Continued external phone and lane tests — December 1

The phone-content experiment replayed the captured UnifiedCall table structure with text and five bitmap substitutions. All49 transactions succeeded and whole-HUD/cluster cleanup each returned to zero changed pixels. The visible result was a bounded blank popup, not the requested full area. The text control was also blank; consequently this is not a valid negative conclusion about every phone content field. The initial model was not snapshotted: the captured template was restored, focus withdrawn, and the three owned resources deleted with absence checks. No car test is admitted from that experiment.

The next test exercised the separate lane-guidance interface. An initial research mapping incorrectly called model37 lane guidance; native serialization alone did not catch that error. The receiver rejected it with conversion error0x25, including the attempted empty-model cleanup. Guidance itself was withdrawn. The exact converter0x2bca82 proves lane guidance requires model27 (0x1b); model37 belongs to navigation-event handling. The captured method14/model40 messages are road-list data, already covered by earlier work, and must not be counted as a new lane-artwork path.

After correction, twelve native model27 serializer/parser roundtrips passed against the pinned008 image. A fresh paired boot accepted all56 external transactions, testing11 combinations of lane count, direction bytes and a flag through method16/tag1, model0x1b000019 and the maneuver description's lane references. These cases did not change the HUD from the no-lane control; there is no claimed visible lane or arbitrary artwork proof. Whole-HUD and cluster cleanup each returned to zero changed pixels. No debugger, receiver code change, V1 change or vehicle contact was used.

A concrete continuation remains: the native lane aggregation compares distance ranges, and the separate advertised navigation-event model carries UTF-16 text. The current follow-up tests a lane range containing the active distance and native-roundtripped navigation-event text. Those pending results are not included in the counts above. Work remains active and incomplete; neither resizing nor these tests establish universal exhaustion.

Private reproduction directories: `outputs/hud-phone-content-route-2026-12-01` and `outputs/hud-lane-route-2026-12-01`. The rejected mapping is retained in the latter's `rejected-type37` directory rather than erased from the record.

## Lane selection and visibility follow-through — December 1

The lane route now has external runtime evidence beyond serializer acceptance. Model27 (LaneGuiding, method16/tag1) is attached through the active maneuver description. Exact008 read-only hardware-breakpoint observations confirm the native converter at `0x2dd2e2`, active-description lane lookup at `0x2b532a`, and bounds aggregation at `0x2b5bd4`. The selected ID is `0x1b000019`; it is not a model37 warning event or a model40 road list.

The range/event replay completed95 transactions:11 lane variants and12 warning-event text variants. No variant changed the HUD from its factory-arrow control. HUD and cluster cleanup each had zero changed pixels and no cleanup errors. Native wire roundtrips and ACKs do not establish text or artwork rendering.

Three further paired boots each completed59 transactions with seven distance cases and exact two-display cleanup. These trace separate stages of the same path:

- The active description contains the lane ID and the receiver aggregates three lane descriptors. Changing maneuver distance2000/1000/484/150/69/20/0 does not activate visible lanes.
- The lane visibility gate uses position-model distance553, not the separately varied maneuver-distance model. Its bounds0–1000 already include553. This corrects the earlier distance-gate hypothesis.
- A seven-lane replay publishes native event `0x1ca` and reaches both the cluster lane widget and the actual HUD lane widget (vtable `0x5fa364`). A read-only scan finds that HUD object, with the road widget as a positive object-scan control. However, no `0x281414` lane-widget render update or `0x281454` clone call is observed.

Private evidence directories: `hud-lane-range-event-2026-12-01`, `hud-lane-selection-trace-2026-12-01`, `hud-lane-visibility-gate-2026-12-01`, and `hud-lane-widget-binding-2026-12-01`. All debugger observations are read-only; debugger pauses can affect timing. No internal calls, receiver code/state overrides, vehicle connection, or V1 edits were used. These are not car-ready trials and do not prove arbitrary artwork through a lane model.

The next concrete check is the widget visibility chain: native update scheduler `0x19fb46` skips widgets when their node or an ancestor has a zero visibility byte at offset `0x36`. Factory display-enable input and guidance-state replay are being tested before diagnosing that node chain. Full-area custom rendering remains unproved; this is not universal avenue exhaustion.


## Lane availability isolated from content selection — December 1

Six additional completed paired boots separated display activation, node visibility, the visibility writer, explicit current-lane selection, statechart action dispatch and live state slots. Three used59 transactions and three used67. A seventh67-transaction replay traced the availability publisher. All seven completed with no cleanup errors and zero differing pixels between the initial and cleared HUD and cluster frames. Guidance-state changes produced factory arrows/loading indicators; no custom full-area HUD was rendered.

The explicit lane request is model34 (ManeuverState, method10/tag5). Native serializer0x16d6e0 and parser0x16d8cc roundtrip disabled and enabled payloads exactly; native converter0x2dd8ba and selection0x2b54f2 resolve the requested lane ID. Runtime0x2b5522 confirms that selection. This fixes an input omission but does not by itself make the widget visible.

Read-only node ancestry establishes that `/Scene2D:hud_2d/Group2D:root/Group2D:hud_Navi/Group2D:hud_NaviLaneGuiding` remains hidden while its navigation parent becomes visible. The native scheduler0x19fb46 skips the lane update because of that node's visibility byte. The general visibility setter observation did not see a lane write; it was not treated as exhaustive coverage of all writers.

The exact008 state tables decode to2736 named states,1630 named external events,5792 total events and10052 transitions. Actual engine slots at0xd10680+0x10 show the lane's availability region654 remaining Disabled, while OnOff becomes On and LastShow becomes active. Thus lane data, distance and the Show request were not the remaining gate in these runs. External event0x4a0 (Disable) occurs at startup; no0x4a1 (Enable) occurs in the observed replay. The parent availability is Enabled.

The native registration0x1a1f58–0x1a1f6c maps signal0x1db to the Disable/Enable pair. A fresh read-only publisher trace catches0x1db=0 from0x2ccc1c (return0x2ccc21). Native0x2ccb24 reads bit6 of configuration byte0x25 via the configuration pointer table0x51c05c. Four isolated native fixture cases0x00/0x40/0x80/0xc0 confirm that only bit6 controls0x1db; bit7 separately controls0x1e4. The public reproduction tool is `tools/verify_hud_lane_availability_008.py`. This fixture supplies synthetic configuration and mocks signal I/O; it is not an externally admitted command, full renderer proof, or permission to change vehicle coding.

These observations concern the emulator's configuration, not a read of the owner's actual coding. Installed V1, receiver application bytes and vehicle configuration were not changed. The paired emulator uses its existing hardware/coding stand-ins; the isolated fixture does not change that baseline. Matching actual vehicle configuration remains an evidence gap. A local filename search found factory CAF data and emulator coding evidence, but no vehicle NCD file; it does not establish that none exists in archives or Drive.

Private evidence: `hud-lane-activation-2026-12-01`, `hud-lane-node-visibility-2026-12-01`, `hud-lane-visibility-writer-2026-12-01`, `hud-lane-current-state-2026-12-01`, `hud-lane-state-actions-2026-12-01`, `hud-lane-state-slots-2026-12-01`, and `hud-lane-enable-source-2026-12-01`. Full-area custom rendering remains unproved. This closes the specific unexplained blank-lane result, not every route to the goal. No new car execution kit is admitted.


## Phone positive control repaired — December 1

The blank phone test was not a valid bitmap-consumer exclusion: its captured selection model0x70 retained selected index0xffff. A fresh paired boot sets that existing model's index to0 while preserving the captured UnifiedCall table and row metadata. The actual HUD now visibly renders `PERF HUD TEST`; uploaded performance artwork also appears in the header icon. Content-cell bitmap substitution removes the text without displaying custom artwork. The28×28,128×128 and408×132 header substitutions remain confined to the popup/header geometry; this does not meet the full-area requirement.

All51 transactions succeed. Cleanup withdraws focus, restores the captured table and both selection models, deletes the three owned resources and verifies absence. Whole-HUD and cluster frames each return to zero differing pixels. As before, the starting table was not snapshotted, so restoration is to the explicit captured-template checkpoint, not an unknown live model. No vehicle contact, V1 edit or receiver firmware change occurred. Evidence is in `outputs/hud-phone-selected-row-2026-12-01`. This replaces the inconclusive blank-control interpretation for these tested fields only.

The following paired replay observes all native navigation visibility regions while selecting the uploaded detailed-intersection picture at150×36 and408×132, with the existing road-slot positive control. All95 transactions succeed and both whole-display cleanup comparisons are exact. Native states reach guidance level3 and PiPStatus_OK; the lane and warning availability remain Disabled, whereas NaviTDA_HUD is Enabled but remains Off. Destination metadata stays NotSet across145 observed state-engine entries.

Registration0x1a2940–0x1a2954 maps signal0x2bc values0/2/1 to NotSet/Kombi/HUD metadata events. Following its publishers reconnects to the previously documented sink-completion functions0x1a7fde and0x1a8002. This is downstream status, not a newly discovered input that chooses HUD. The prior constructor/default-selection analysis in `HUD-STOCK-VIDEO-ALTERNATIVE-2026-11-30.md` still applies. Evidence: `outputs/hud-picture-visibility-slots-2026-12-01`. The next preflight tests only read access to diagnostic coding identifiers in the local emulator; no writes or car access are authorized by that preflight.


## Read-only coding comparison is executable — December 1

An unmodified paired-emulator diagnostic preflight accepts `22 30 00` and `22 30 01` through the normal loopback CAN transport. Replies contain144 and252 coding bytes respectively. Their leading128 bytes exactly match the earlier read-only function-processor memory captures at the area pointers0xf1e4 and0xf1e8. Area3000 byte0x25 is0, consistent with the observed lane-availability=false publisher. These are emulator values, not the car's.

A separate copy-on-write clone of the emulator work/state directory tests the normal coding-write interface with the identical, just-read area3000 payload. It returns `7F 2E 33`; no write is accepted, no security-access request is attempted, and the prospective bit-change branch is never reached. Immediate readback exactly matches the original. The clone's seven source/runtime firmware images match the originals by SHA256, and both display frames remain pixel-identical. The original emulator state is not used by that clone. Evidence: `hud-coding-read-preflight-2026-12-01` and `hud-lane-config-protocol-2026-12-01`.

`tools/read_hud_lane_coding_008.py` is now a concrete read-only vehicle comparison tool. Default execution prints an offline plan. Explicit execution uses the existing exact008 identity checks (`22F197`, `22F101`) and only then sends `223000`. It rejects unexpected response length/identity and retains negative replies without session changes, writes, resets or retries. The decoder passes the actual emulator reply, both bit values, negative/malformed responses and identity-stop checks. The car has not been contacted and this tool has not been validated on-car. Installed V1 stays running and unchanged; there is no test display to clear.

The remaining lane question is whether the actual vehicle's coding agrees with the emulator's disabled setting. A valid positive reply would answer that specific question, not prove arbitrary custom artwork, full-area coverage, or an installation-ready performance HUD. No claim is made that every possible route is exhausted. The full-area objective remains active and incomplete.


### Existing capture check for vehicle coding

The continuation checks141 local PCAP files (106 unique by SHA256) for the missing area3000 response. Strict TCP reassembly finds no diagnostic6801 flows among successfully parsed captures; two captures fail extraction. A raw `60 F4 62 30 00` reply-signature check is also negative in every capture, including those two failures. No coding response is recovered. Existing top-level and recursive archive extension inventories list no NCD/CAFD backup. These bounded checks do not exclude proprietary or uncollected backups. Evidence: `outputs/hud-coding-capture-search-2026-12-01`. The actual vehicle coding value remains missing; the read-only tool is prepared and has not been run on the car. The goal remains incomplete, without a claim of universal avenue exhaustion.


### Configuration stand-in boundary and current impasse

The Supra recipe delegates to `rr_bo.variant_steps`; its `kss` setup writes the coding stand-in directly into generated `k_image.bin`. There is no separate coding-file input in that setup. Changing that default to force lane availability would change the emulated function-processor image and would not establish an externally admitted car command. No such edit was made. Existing emulator hardware/configuration accommodations remain as previously documented; the original firmware inputs and installed V1 were not changed.

The same missing actual-vehicle coding evidence has now persisted across three consecutive goal turns, including the capture search and this stand-in check. The task is at an input-dependent impasse, not complete and not universally exhausted. The prepared identity-gated read-only `tools/read_hud_lane_coding_008.py` comparison is the concrete next prerequisite for the lane branch. A positive lane-availability bit would still not establish a full-area custom-artwork attachment. No full-area car rendering test or installation is ready. No new renderer test was run in this final check.


## Resumed external picture-selection experiments — December 1

The missing vehicle coding applies to the lane branch, not all rendering routes. Work resumed with an actual paired008 external-input experiment outside that branch. Previous detailed-picture direction trials had held the separate maneuver-type field fixed. The new trial sends every supported value0..5 for branch3, intersection7, roundabout10, tunnel13 and destination49, with both150×36 and408×132 uploaded performance images. Each selection refreshes the description and corrected distance484, flushes the application and holds for3seconds.

All60 cases complete in one normal paired boot, with665 successful request/reply transactions. All60 held HUD frames are pixel-identical and show the factory right-turn arrow, not the performance image. The same uploaded resource renders in the road-slot positive control. Each model's whole-HUD and cluster cleanup matches its starting checkpoint with zero changed pixels and no cleanup error. Client and boot exits are zero. Seven input/runtime image hashes are unchanged. The run uses normal loopback messages and the existing emulator accommodations, with no debugger or new receiver-image edits. Supported scalar values do not establish that every cross-model combination represents a real factory maneuver. This is bounded negative evidence, not universal exhaustion.

Private evidence: `outputs/hud-picture-maneuver-types-2026-12-01`. Exact replay sources are retained under `tools/emulator_picture_selection_008/maneuver-types`. They depend on the existing private emulator and profiles; copy the directory to a fresh workspace `outputs` directory before execution from the workspace root. Do not run these oversized-image research cases on the car. No V1 source or installation files changed. Full-area custom rendering remains unproved.


### Passive selection and list-state bitmap reference

A second normal paired boot tests two previously omitted graph fields: the description's passive flag together with the list's passive selection, and the list-state icon resource reference. The existing uploaded performance bitmap is supplied at150×36 and408×132. Passive-only runs2 held cases at guidance state2. List-icon and combined passive-plus-list-icon each run8 cases across states2/4/7/8. The passive client had loaded before the source was extended to four states; this coverage difference and an equivalent reconstruction are retained explicitly. Wire requests and reports are authoritative.

All343 transactions complete successfully. Passive-only hides the turn arrow; the other states show factory arrows or the loading indicator. Inspection of representative frames and pixel grouping finds no custom performance HUD. The independent road-image positive control bypasses the experimental graph transformations and renders the uploaded resource. All three contexts have zero differing pixels on both whole displays after cleanup, no cleanup errors, and verified owned-resource absence. Seven firmware image hashes remain unchanged; the boot and clients exit zero. The car and V1 were not contacted or changed.

Evidence is in `outputs/hud-passive-list-picture-2026-12-01`; the final extended replay sources are under `tools/emulator_picture_selection_008/passive-list`. The current source would run four states in all three contexts; do not retroactively attribute that coverage to the initial passive-only result. The analysis requires a `firmware-before.json` hash manifest in its private evidence directory, as retained in the bundles.

The additional advertised model5 was checked against the actual receiver converter0x2bc954. Its branch0x2bc9a4 uses0x2dd04e and0x2dd03a to copy a16-bit and32-bit scalar; it does not traverse the uploaded-picture members used by the five high-detail branches in this function. This bounded inspection did not establish a new custom-artwork command. Model5 was not transmitted in these experiments, and this is not an assertion that every indirect consumer is exhausted.

The resumed work therefore executes78 new held cases and1008 successful transactions beyond the lane impasse. Neither a full-area custom renderer nor an installation-ready car test is proven. These results do not establish universal impossibility. The previous lane-only blocker must not be interpreted as excluding all other interfaces.


## External sink context and additional table consumers — 1 December 2026

A normal paired 008 emulator boot tested 13 captured, native-roundtripped CCP configurations crossed with active/passive guidance and states 2/4/7/8. All 104 held cases (325 transactions) retained the actual DisplaySink selection 1, 460×237. No performance video was sent because the required HUD selection 0 never arrived. This is a negative result for this matrix, not every sink policy. Both screens returned pixel-exactly to baseline; unsubscribe was sent, cleanup errors were empty, and all seven runtime/input image hashes matched.

A separate captured Notification model0x69/type25 test accepted 56 transactions but its factory control did not visibly activate. Its bitmap results are inconclusive, not a consumer exclusion. The captured template was explicitly established and restored; no initial factory snapshot was available. Whole-HUD and whole-cluster cleanup each had zero differing pixels, with unchanged image hashes.

The Popup model0x6a/type26 wire shape was adapted from the captured Notification table and given the last advertised selection-model slots, with index0. This is an adapted schema experiment, not a captured Popup replay. The first attempt failed on a fixture pathname before model requests and is retained separately. The successful run accepted 65 transactions and activated a HUD popup. Custom artwork appeared in its small header; a sole content cell did not produce readable text. The generated report's phrase “Captured popup-event model69” is inaccurate: the source capture is Notification, converted to Popup before transmission.

A fresh 65-transaction boot used the Popup's advertised two-column layout. Content column1 visibly renders `BOOST -- PSI`, establishing a positive text control and correcting the one-column ambiguity. The six bitmap cases test header/content at 28×28,128×128 and408×132; none establishes the required full-area surface. Both Popup boots restore both screens pixel-exactly, delete their owned resources with absence checks, and preserve all seven input/runtime image hashes. All connections are emulator loopback; V1 and receiver firmware were not changed. These are research scripts, not admitted car-test runners.

Reproduction source is under `tools/emulator_picture_selection_008/{sink-context,notification-table,popup-table,popup-two-column}`; private evidence retains all wire messages and actual HUD/cluster frames. Popup five-row and multiline text extent is the next live emulator experiment; the Notification selection ambiguity also remains concrete work. Full-area acceptance remains incomplete.


### Positive-control and text-extent follow-through

The five-row Popup trial is externally accepted but displays three visible text rows inside the same measured screen-space changed rectangle [172,54,444,186], 272×132 pixels including its frame. LF and CRLF appear as unsupported characters within a line; they do not create extra full-area rows. This coordinate bound is an emulator screen measurement, not an on-car optical measurement. The first text-only adaptation cleared both screens exactly but attempted removal of an unused, never-uploaded bitmap. The receiver rejected that deletion; its cleanup report is not a clean pass. The original run is retained under `first-run-cleanup-bookkeeping-error`, and the corrected runner tracks only resources actually uploaded and asserts cleanup success.

Notification was then retried with explicitly selected row0 and advertised independent selector slots. All65 transactions and exact two-display cleanup pass, but its factory control still does not activate. The original008 HUD List dispatcher0x2b0c14 has explicit branches for types22/23/26/28/45/47/48; type25 follows default0x2b0c30. This explains this dispatcher behavior, not every possible notification presentation elsewhere. The native table getter's acceptance of25 does not establish a HUD rendering branch. No universal exclusion is claimed.

RadioTune remains a distinct concrete experiment: type48 branch0x2b0c70 selects style4 through0x2b0e98, while Popup uses style7 through the same function. Its two-column candidate has a positive text control and an explicitly labeled hypothesized wire uniontag12. Results must establish rendering, not merely ACK, before any custom-content claim.


RadioTune's external run completes65 transactions, activates its tuner-style HUD popup, and clears both displays pixel-exactly with no cleanup errors or firmware-image differences. Factory, selected factory, text, and all six bitmap substitutions are pixel-identical within [172,54,444,186]. Thus RPC acknowledgement and focus activation are observed, but schema decoding and custom-content binding are not established. The text control is blank; this must not be described as an exhaustive exclusion of every RadioTune data field. No full-area car drawing test is admitted from it.


### RadioTune schema correction and clean text rerun

The corrected Popup text-only repeat completes69 transactions with no cleanup errors, absent owned resources, and pixel-exact cleanup on both displays. All seven runtime/input image hashes remain unchanged. Its nine row/linebreak cases reproduce the same popup bound; this is clean withdrawal evidence, not full-area success.

The RadioTune title-reference follow-up repeats65 acknowledged transactions and exact cleanup but still has a blank custom-content control. Inspection of the captured factory producer then identifies the actual union sequence: Generic1, Coverflow2, Entertainment3, IncomingCall4, LastDestination5, Notification6, Popup7, Carousel8, UnifiedCall9, VoiceRec10, RadioTune11. The previous hypothesized variant12 is wrong. Those two runs demonstrate focus activation, not a valid RadioTune content conversion; they cannot exclude that renderer.

The first variant11 replay is rejected at the initial empty-table publication with method11 error9, before image/text resource allocation or focus changes. Its exception and emulator shutdown are retained, not counted as a renderer result. The producer's RadioTune serializer0x2923664 writes an Entertainment member at+4 followed by TuneInfo at+0x44. TuneInfo serializer0x292456c writes its string through0x27f037c. This missing trailing string explains the incomplete candidate. A complete-schema replay adds that string and sends `BOOST -- PSI` through it; its result remains pending until actual output and cleanup are checked.


The complete-schema RadioTune replay now visibly renders `BOOST -- PSI`. All65 transactions complete; the six bitmap cases place custom artwork only in the small header or remove row text, not across408×132. Both complete-display cleanup comparisons return zero differing pixels, cleanup errors are empty, and all seven input/runtime image hashes match. This repairs the RadioTune positive control and establishes a genuine additional custom-text consumer, but its screen-space popup bounds remain [172,54,444,186]. The corrected Popup text replay and complete RadioTune client/boot exits are zero.

The completed valid-run and retained wrong-variant-run reports in this continuation contain840 acknowledged transactions in total. That number includes130 wrong-variant RadioTune acknowledgements and must not be presented as840 successful rendering conversions. Failed fixture/incomplete-schema attempts and the first text-cleanup bookkeeping error are archived separately. No installed V1 file, receiver image, or vehicle configuration was changed. Full-area acceptance is still not met; no full-area car drawing/installation test is ready. These runs do not establish universal impossibility. The actual-car lane-coding comparison is still the prepared input-dependent route; it is not a blanket exclusion of unknown interfaces.


## Basic destination and explicit diagnostic-session follow-through — December 1

The actual factory controller writer at0xbadac4 reproduces the model5 basic DestinationReached payload in three native fixtures: eight bytes, containing model identity, type, maneuver enum and a16-bit stopover value. It has no picture member. Stream snapshot/write boundaries are supplied; this is a serialization proof, not a renderer substitute. The separate external trial selects model5 while placing our uploaded bitmap in the list-state icon reference. Two image sizes crossed with guidance states2/4/7/8 and maneuver values0..5 give48 held cases and325 acknowledged transactions. Representative captures show factory arrows or the loading animation. The road-slot control renders the same uploaded performance image. Both entire displays return to baseline with zero differing pixels, no cleanup errors and seven unchanged image hashes. This closes an omitted basic-model experiment, not all indirect consumers. Sources: `tools/emulator_picture_selection_008/basic-destination-icon` and `tools/verify_basic_destination_writer.py`. Private evidence: `outputs/hud-basic-destination-icon-2026-12-01`.

The earlier coding probe did not attempt extended session after default-session denial. A disposable copy of the existing emulator now receives1003 successfully, followed by an identical-data2e3000 write. The write returns7f2e33;223000 readback is byte-identical, and1001 successfully restores default session. No coding bits changed, no security-access operation was attempted, and no receiver image was edited. Both displays match baseline exactly and all seven cloned image hashes remain unchanged. This rules out the omitted session transition for that write, not every lane-enablement route. Reproducer: `tools/emulator_picture_selection_008/extended-session-coding`; supply a private disposable `work` clone matching the retained manifest. Private evidence: `outputs/hud-extended-session-coding-2026-12-01`. No vehicle or V1 operation occurred.

Exact factory create requests are now being tested externally. The captured guidance request differs from the replay client only by vendor BMW; its trailing integers remain3,3,1. The captured list request additionally uses application “IC List Control” and integers3,2,16. These fields are recorded without assuming every integer is a version number. Existing synthetic admission fixtures do not replace this network comparison. Results remain pending.

The captured guidance create request now completes the104-case matrix in a fresh paired boot, with325 acknowledged transactions. Its470-byte capability body is identical to the previous empty-vendor request. All cases retain selection1/460×237; no performance video is sent without selection0. Both displays clear pixel-exactly and cleanup errors are empty. All seven firmware/input images remain unchanged. A deliberately broader30-file binary manifest detects a changed `state/eep.bin` during ordinary emulator operation; therefore “all emulator files unchanged” is not claimed. The firmware comparison is restricted explicitly to the seven pinned images. Evidence: `outputs/hud-factory-create-identity-2026-12-01`; source: `tools/emulator_picture_selection_008/factory-guidance-identity`.

The exact captured list create request also completes65 transactions, six bitmap substitutions and the positive `BOOST -- PSI` control. Its capability response is identical to the earlier client, and all11 corresponding held/cleared HUD screenshots are pixel-identical to the complete-schema RadioTune run. Both full-display cleanup differences are zero, cleanup errors are empty, all owned resources are checked absent, and seven pinned images are unchanged. Thus these captured identity/version differences do not enlarge this renderer. Evidence: `outputs/hud-factory-list-identity-2026-12-01`; source: `tools/emulator_picture_selection_008/factory-list-identity`.


### External video-header destination comparison

A fresh paired boot sends performance video tagged cluster1 → windshield0 → cluster1 at each of guidance states2/4/7/8, using the exact captured guidance create body. The ordinary sink completion follows the receiver's actual request; no internal selection is forced. All12 held cases retain requested selection1/460×237. The client sends264 performance frames and two transparent cleanup frames, with34 acknowledged Guidance transactions. Actual screenshots show performance artwork in the cluster, while the HUD retains factory guidance. The windshield-tagged frame uses277×160 input content and still affects the existing cluster texture; “the entire mismatched frame was discarded” is not claimed. The tag does not create a HUD renderer or move the texture there in this sequence. The native24-case metadata fixture separately confirms matching-plane notification filtering; its synthetic limits remain explicit.

Both full-display cleanup comparisons are zero pixels, no cleanup errors occur, and all seven firmware/input images match. The broader manifest again identifies writable emulator `state/eep.bin` as changed; it is not a firmware-image difference. Boot/client exits are zero. Evidence: `outputs/hud-video-header-destination-2026-12-01`; source: `tools/emulator_picture_selection_008/video-header-destination`. This video input is an emulator transport, not proof of a physical Supra video-injection connection.

This continuation has executed basic-model selection, the previously omitted extended diagnostic session, exact captured application creation, and external video-header destination comparisons. None proves our content across408×132. Full-area car drawing and installation remain unready; no V1, receiver firmware, or vehicle setting was changed. The next presently grounded input-dependent experiment remains the actual receiver coding read for the lane-availability predicate. The prepared read-only tool requires the car and exact identity; no unsolicited write or firmware change is proposed. These bounded results do not justify claiming every conceivable avenue exhausted.


## IncomingCall renderer: corrected candidate and external positive control — December 1

The resumed offline candidate was initially mislabeled Coverflow. That identification was wrong: advertised numeric type23/config tag8 is IncomingCall. The first two80-transaction runs and a third80-transaction read-only observed repeat used the wrong wire uniontag2 and rendered a blank panel. Their ACKs do not establish content decoding or exclude IncomingCall artwork. Historical private directory names `hud-coverflow-artwork`, `hud-coverflow-titles` and `hud-coverflow-binding` are retained with this correction. Each run has exact two-display cleanup, no cleanup errors and seven unchanged firmware-image hashes.

The observer reaches model0x67/type23 but sees zero content fields. Its12 model/header evaluations and24 text-reference calls confirm the missing population rather than a valid selected bitmap being rejected. Hardware breakpoints perturb timing; the observer verifies loaded code and performs no data/register writes.

The factory producer identifies IncomingCall uniontag4. HmiMain3D vtable0x31a4788 points to writer0x29210d8, which serializes GenericList at+4 and CallerInfo at+0x40. CallerInfo vtable0x31a2368 points to writer0x291ff38: string, string, u32, string. The corrected external client includes this complete tail. The u32's semantics are not established by the writer; bitmap-ID substitution in that field remains a labeled hypothesis. The corrected payload visibly renders `PERF HUD TEST` and `BOOST -- PSI`. This repairs the positive control. Full artwork-position and cleanup results follow once the run completes.

The complete IncomingCall run finishes95 acknowledged transactions and12 bitmap substitutions: header, row icon, content cell and the hypothetical CallerInfo u32 reference at28×28,128×128 and408×132. Custom text is visible in the positive control; header/icon changes stay small, while content/u32 substitutions do not establish a large image. Every held changed rectangle stays within [172,54,444,186],272×132 screen pixels. Both complete displays return to baseline with zero differing pixels, cleanup errors are empty, owned resources are checked absent, and seven pinned input/runtime images are unchanged. Client and boot exits are zero. These results establish an additional custom-content renderer but not408×132 output or a full-area car test.

Correct reproduction source: `tools/emulator_picture_selection_008/incoming-call-complete`. Private evidence includes `outputs/hud-incoming-call-complete-2026-12-01` plus all three retained wrong-variant directories. The240 ACKs in those wrong-variant runs are not successful model conversions. The numeric-type/name error and its correction remain explicit. No car contact, V1 modification, receiver firmware modification or universal avenue-exhaustion claim was made.


## Engine-running and motion inputs — December 1

The prior retained sink-context runners supplied ignition but no cyclic engine-data or speed messages. The next experiment addresses that omission through the emulator's external CAN port, retaining the unchanged receiver and graphics images. It tests engine-state0/RPM0/speed0, state2/RPM800/speed0, state2/RPM2500/speed30 and state2/RPM3500/speed100, crossed with maneuver distances484/69 and guidance states2/4/7/8. These are synthetic driving inputs to a disconnected emulator, not vehicle operation.

All32 cases finish in one paired boot with112 acknowledged transactions. Every sink request remains selection1,460×237; no performance video is sent because the required HUD request never occurs. HUD captures visibly show31 and101km/h for30 and100km/h inputs. Processor-link record16b0 changes through values whose final two bytes are0,800,2500,3500,0, matching supplied RPM and restoration. This establishes reception of those data, not every vehicle-running policy predicate. Both complete displays return to the initial zero-speed/engine-off checkpoint with zero differing pixels, no cleanup errors, and seven unchanged pinned images.

Exact008 function-processor handler0x10d6802 independently executes in eight native fixtures: four input pairs with correct and deliberately incorrect CRC. Native checksum, field extraction and setters execute; the counter/timing gate returns the calculated CRC-valid result, and fault/queue delivery are substituted. Correct cases store RPM/10 at0x3fa8 and the supplied two-bit engine field at0x3fab. Incorrect CRC leaves sentinel fields unchanged. This confirms the wire extraction used by the test; it is not proof of the paired emulator's downstream engine-running policy.

A second fresh boot tests the initialization-order alternative, supplying engine-state2/RPM2500/speed30 from initial wake-up before session creation. All104 cases across13 captured CCP configurations, active/passive selection and four guidance states complete with325 acknowledged transactions. Every request remains selection1,460×237 and zero performance video frames are sent. Both complete displays return pixel-exactly to their initial engine-running/speed30 checkpoint, cleanup errors are empty and all seven firmware images match. Both runner exits are zero. This rejects these inputs and this initialization order as sufficient; it does not establish every external policy predicate.


## Updated upstream producer replay — December 1

During the engine-input experiments, upstream PR232 advanced from bd60955c35b3a3655a23dcb2eedf64581f563b70 to84db9f8146d74e2da2f3a016699da65b4b9af92e. Its unified player adds a Supra cluster profile; its documentation still explicitly leaves native Supra HUD selection unverified. The replay compiles and executes the pinned producer's create_string/guidance_start bodies against its actual headers, recording100 emitted external requests. RPC replies and refresh are recorder substitutes at this producer-emission stage; this is not execution of the QNX player. The paired receiver replay then submits those emitted requests through its normal external interface, including detailed-picture, lane, initialization and guidance-state changes. Generated upstream files remain private.

The fresh paired008 boot supplies engine-state2/RPM2500/speed30 from wake-up. All129 transactions and21 held cases finish. Every DisplaySink request remains selection1,460×237; zero performance video frames are sent because the receiver never requests HUD selection0. Inspected windshield captures show factory guidance and31km/h, not performance artwork. Both complete displays return to the initial checkpoint with zero differing pixels; cleanup errors are empty, uploaded resources are removed and checked absent, and all seven pinned images retain their hashes. Boot/client exit successfully. No new firmware alteration, internal selection override, vehicle contact or installed V1 change occurs.

Source: `tools/emulator_picture_selection_008/upstream-232-replay`. Private evidence: `outputs/hud-upstream-232-replay-2026-12-01`, including pinned source provenance, emitted requests, wire replies, display captures and processor-link logs. The two preceding engine runs are retained in `hud-engine-motion-sink-2026-12-01` and `hud-engine-startup-sink-2026-12-01`. Together these runs complete566 transactions and157 held cases; none proves full408×132 performance output. These finite results do not establish universal exhaustion or justify a full-area car installation. The goal remains active and incomplete.


## A102 parameter boundary on actual008 execution — December 1

The earlier native routine-length fixture targeted004. A fresh paired008 external CAN run now compares valid RGB and grid starts with a one-byte-short RGB request and a request extended by four drawing-data bytes. Both invalid lengths return7f3113; valid controls and all five STOP requests receive positive acknowledgements (nine transactions total). The rejected cases leave both complete displays pixel-identical to baseline. Every post-STOP image also matches baseline exactly, all seven pinned images retain their hashes, and boot exits zero. The visible RGB rectangle is the408×132 factory brush, not uploaded custom artwork. This closes a firmware-version admission gap; it does not establish all possible diagnostic commands exhausted.

Evidence: `outputs/hud-a102-parameter-boundary-2026-12-01`; reproducer: `tools/emulator_picture_selection_008/a102-parameter-boundary`. No V1, vehicle or firmware changes. Full-area custom performance output remains unproved.


## External composite-text consumer — December 1

The owner resumed work beyond the lane-coding impasse. Accepted resource type10 had only isolated native converter/cache evidence; a new paired008 run supplies it through ordinary B00E upload and selects it in the actual HUD renderer. The captured HMIMain3D vtable0x31a1f48 resolves writer0x2925fac, whose array writer0x2925f1c iterates TextStruct members; TextStruct writer0x29243a4 supplies the base fields, two-byte text tag and string. These are static producer observations, not a claimed full native serializer execution. The external resource uses variant11 and byte-counted TextStruct elements. The create response advertises eight composite resources at0x0a000000,30-character text capacity and three elements. Slot0x0a000007 is checked absent before use.

One, two and three segments are crossed with single-row, three-row and three-column table layouts. All68 transactions complete and the actual HUD captures show supplied text. The one- and two-segment captures truncate the first string to PERF HUD TE; the three-segment image visibly includes PERF HUD TEST, BOOST -- PSI and RPM4250 SIM. Every changed rectangle remains [172,54,444,186],272×132. Different row/column layouts produce identical output for the same segment count. Thus accepted composite content supplies multiple visible strings but does not enlarge this selected renderer. Both full-display cleanup differences are zero, all three owned resources are removed and checked absent, and seven pinned images retain their hashes. No car contact, V1 change, firmware edit or internal selection override occurs.

Reproducer: `tools/emulator_picture_selection_008/composite-text`; private evidence: `outputs/hud-composite-text-external-2026-12-01`. This closes an unexecuted external consumer test, not all possible routes; full408×132 custom performance rendering and its car test remain unproved.
