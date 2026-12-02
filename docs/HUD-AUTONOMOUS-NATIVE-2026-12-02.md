# Autonomous full-area rendering research

V3 deployment must not flash or modify the physical receiver firmware. This experiment modifies only a fresh emulator application copy to isolate the internal operations needed for continuous 408×132 rendering. It is not a vehicle package or evidence of a stock external binding. V1/V2 and the original receiver images remain unchanged.

The reference is the [32-frame debugger-assisted proof](HUD-DOUBLE-BUFFER-2026-12-02.md). The new component moves pixel generation, resource ownership, inactive-buffer recreation, assignment and invalidation into the receiver application's normal widget callback. The host sends diagnostic START/STOP over the emulator's loopback endpoint and records screenshots and read-only QMP observations. It does not supply per-frame pixels, write guest memory, stop execution, or invoke native functions through a debugger.

## Native operations

The stock TestBmp callback is `0x297fe2` (Thumb). The component retains it and uses the existing widget/provider/property objects. Two independently owned factory bitmap allocations provide work buffers; the original bitmap is retained and never overwritten.

| Operation | Native entry | Ownership/lifecycle |
| --- | --- | --- |
| Select widget graphics context | `0x19fb74` | Required before graphics operations |
| Resolve fixed bitmap name | `0x298330` | Existing factory selector names |
| Load/detach provider bitmap | `0x2e9de4` / `0x2e9dec` | Transfer allocation to an owned wrapper |
| Construct/bind image wrapper | `0x365a4c` / `0x365b48` | Bitmap destructor `0x2976a0` |
| Retain/release GPU use | `0x366ce0` / `0x366d38` | Separate from shared-pointer ownership |
| Recreate inactive GPU image | `0x365ce0` / `0x365bd0` | Only inactive buffer; native descriptor identity checked |
| Invalidate widget | `0x19fcfc` | Native scene invalidation |
| Assign owned image | `0x2141e2` | Property current-image slot `+0x34` |
| Prepare image property | Property virtual entries `+0x74`, `+0x64` | Existing native preparation path |

A failed final GPU destruction consumes its use hold. The component quarantines the remaining owner and retries destruction without decrementing the hold twice. Acquisition counters are not whole-system memory statistics. Independent HMI heap accounting follows native diagnostic `0x193550`; GPU/device pools remain outside that accounting.

## Failed integration and identified cause

The first paired smoke run saved 297 custom-scene captures and produced zero matching custom frames. Exact HUD/cluster cleanup passed, but flat heap usage was not accepted as active-rendering stability. A second build recorded one callback entry and zero returns from the original tick. The object's allocated size and visible node ancestry were correct.

The receiver ABI uses `r4` as native thread context. Captured `0x3918b8` calls `0x3a4108`, which reads `[r4+0x88]` before resolving thread-local state. Clang's AAPCS code used `r4` as a general working register. Merely preserving it on function entry/exit does not preserve its value during outgoing native calls. LLVM's attempted register-reservation options did not change the generated instructions and were rejected as a fix.

Build H introduces explicit assembly entry and call boundaries: capture incoming native `r4` before compiled C, pass that context as an argument, restore it for every outgoing native call, then restore the C caller's saved registers. No global TLS variable is used. A compiled fixture verifies 32 pixel patterns, cleanup, all 235 outgoing native calls and 33 wrapper returns with a sentinel `r4`. Graphics operations in this fixture are stubbed; it is not a paired-renderer proof.

## Evidence and reproduction

Source: `tools/emulator_picture_selection_008/autonomous-native/`. Private build manifests, original bytes, emulated images, memory snapshots and captures remain outside Git.

`build_component.py` pins the exact native code hash, generates the component and a bounded patch manifest. `prepare.py` verifies all eight original emulator hashes and applies that manifest only to a new isolated directory. `run.py` launches paired emulation without debugger options. `analyze_run.py` checks every saved custom capture, including mismatches omitted from the successful-frame list, exact cleanup, recorded QMP operations and HMI heap samples.

## Paired Build H result

The corrected native component completed 300 updates. All 99 saved custom captures match exactly, covering 97 distinct frame identifiers over 24.77 seconds. Native completion rate over the sampled interval is 10.891 updates/second. No debugger or host per-frame write/call drives this result. Both displays restore pixel-exactly after STOP; component allocation/free counts are 2/2, with zero private owners, GPU use holds and owned pixel bytes after cleanup.

Cold heap usage increases by 215,816 bytes in six chunks. This is **not** accepted as exact allocator-baseline cleanup. The retained original chain is proven in the cleared snapshot: property current/previous slots → original wrapper → original bitmap → original 408×132 pixel allocation. The 215,432-byte pixel chunk includes its eight-byte heap header. The component holds no owner or GPU-use reference after cleanup; native property references remain. A warmed-baseline repetition is needed to prove that retained native state is bounded.

Evidence: `outputs/v3-autonomous-native-smoke-h-2026-12-02/scene/independent-analysis.json`, `original-retention-chain.json` and `heap-retention-diff.json`.

## Sustained Build I and factory priority

Build I completes the sustained interval: 356/356 captures match exactly, including 354 distinct frame identifiers over 89.809 seconds. Native completion is 988 frames over that interval, or 11.001 updates/second. Five HMI heap samples stay at 6,136,152 bytes over 60.716 seconds. Component ownership remains fixed at two work buffers and three GPU holds, then returns to zero. Both display cleanups are exact. Cold heap retention is 215,968 bytes in eight chunks; exact cold-baseline heap cleanup is still not claimed.

The independent factory-popup control exposes a real arbitration failure: the HUD with TestBmp active differs from the factory-only popup by 26,257 pixels. The cluster comparison is exact. Custom rendering remains exact after popup withdrawal, and final cleanup is exact, but this does **not** establish factory priority. The next cooperative experiment explicitly withdraws TestBmp before sending the factory request, then restarts it after factory withdrawal. Such a sequence tests controller orchestration, not automatic receiver arbitration or asynchronous warning handling.

Private evidence: `outputs/v3-autonomous-native-sustained-i-2026-12-02/scene/`.

Compiled ARM failure fixtures cover allocation, binding, GPU acquire/recreate and failed-destruction quarantine/retry cases. They verify TLS and modeled ownership accounting with explicit native failure stubs. They do not establish actual allocator-exhaustion or GPU-driver failure behavior. The final K suite has ten cases, also covering missing property, missing original wrapper and invalid original geometry.

## Faster Build J and controlled handoff

Removing the six-tick divider increases native completion to **56.798 updates/second** over 74.967 seconds. All 295 captures are exact and distinct. This is measured emulator native completion, not a physical-panel refresh guarantee; host screenshots sample more slowly. The changing pixels are synthetic artwork, a moving marker and a frame counter, not live vehicle telemetry.

The run first performs START/STOP warmup, then records its baseline. Four active HMI heap samples stay at 6,111,816 bytes. Custom allocations/frees finish at 4/4 across warmup and the measured run, with zero private owners, GPU use holds or owned bytes. Both displays restore exactly. Final HMI in-use bytes exceed the warmed baseline by eight bytes, with unchanged allocation count and footprint: one 56-byte native metadata allocation is replaced by a 64-byte allocation. The original pixel allocation is replaced by an equal-sized allocation. Strict heap equality is deliberately still unpassed; this is not an unexplained growing pixel-buffer allocation.

The cooperative controller sends STOP before the factory popup request and START after factory withdrawal. HUD and cluster then both match the independent factory-only controls exactly, resumed custom pixels match exactly, and both scenario cleanups match exactly. This establishes that sequenced controller handoff works. It does not establish automatic receiver priority, an integrated head-unit pre-send hook, or asynchronous warning/navigation arbitration.

Private evidence: `outputs/v3-autonomous-native-warm-j-2026-12-02/scene/independent-analysis.json`, `factory-coexistence.json`, and `heap-retention-diff.json`.

## Paired fault recovery and native automatic clear

The first injected-failure build stops before mutating frame 24. Two restart cycles render custom pixels, report error 12, release all custom ownership and clear both displays after the controller sends STOP. Both return exactly to the warmed HMI heap baseline (5,680,176 bytes; allocation count and footprint also match).

Build K strengthens failure behavior: after ownership cleanup, it disables the diagnostic widget and immediately calls the original tick with the correct native TLS context. That consumes the internal dirty flag and preserves the failure until a fresh START. This is confined to the modified emulator copy.

Two paired K failure/restart cycles pass. Each renders custom pixels before the injected frame-24 failure, then returns **both displays exactly to their normal baseline before any external STOP**. Exact normal output is observed approximately 0.234 seconds after the fault is observed, subject to screenshot/poll cadence. Starts advance from 2 to 3 after initial warmup. Private ownership, GPU holds and owned bytes are zero after each cycle. Both cycles return to the exact warmed HMI baseline of 5,703,880 bytes, with matching allocation count and footprint.

Evidence: `outputs/v3-autonomous-native-fault-i-2026-12-02/scene/fault-recovery.json` and `outputs/v3-autonomous-native-fault-k-2026-12-02/scene/fault-recovery.json`. This is an injected application failure before image mutation, not a claim that arbitrary driver faults, power loss or every factory warning are covered.

## Deployment conclusion

The native operations needed for autonomous full-area rendering, buffer replacement, invalidation, cleanup and controlled factory handoff are demonstrated in isolated emulator copies. The physical receiver and installed V1/V2 have not been contacted or modified; all eight original emulator inputs were rehashed unchanged after these tests.

A deployable non-flashing V3 is still unproved. No tested stock receiver service connects a head-unit-owned numeric RIC image to the named TestBmp provider or its image property. The new retained-resource test also shows that raw image replacement does not update an already-decoded pixel buffer automatically. A supported external consumer binding/refresh contract or an admitted volatile application extension remains necessary; debugger initialization and modified emulator callbacks are research tools, not that deployment mechanism.

## Saved source and private evidence

Implementation and independent fault audit are pushed through `af4af9d` on `v2-ux`. The private evidence contains 5,125 inventoried source/evidence files, including failed experiments, native build manifests, screenshots, memory snapshots and reports. Duplicate full emulator images are represented by pinned originals and exact isolated patch manifests. Extract both independent ZIPs into the same directory.

| Archive | Bytes | SHA-256 |
| --- | ---: | --- |
| [Drive part 1](https://drive.google.com/file/d/111v2o6dF7Xtq-6xUtCRwww-UZpvNvoxe/view) | 82,474,319 | `3dc83cb3f97e39a91c92b254358e67b3eb3a7dbd46d7f7ffa17dc617b09ae663` |
| [Drive part 2](https://drive.google.com/file/d/1K_PPwzGDVpsy4n1Wa1eRg6otwn3OQEpJ/view) | 69,056,982 | `7f91bdf24438720391d89d35cfd79b3a3fbd8782fc0d71a89e83277b83345eb9` |

Drive metadata verifies both exact uploaded sizes and owner-only permissions. The original combined local ZIP is 151,391,965 bytes, SHA-256 `db26b4b3294da5b4db7f7d3ee7b4d00ee6fac654e84e7c6bade257b8467034ec`; the connector's 100 MiB limit required splitting the evidence into two independently readable archives.

The remaining deployment boundary is [external resource-to-widget binding](HUD-NONFLASH-EXTENSION-2026-12-02.md). A modified emulator component does not establish an installable, non-flashing receiver extension or an existing head-unit API for these internal calls.

## Automatic check-control warning suppression: isolated N experiment

The factory warning path is traced to an actual HUD request. Native HmiCcHud_ReqShow/Hide at Thumb0x1a6a7e/0x1a6a76 changes request slot4. Native getters0x1a5c00 and0x1a5bf4 return its request byte and 2D node; the native renderer at0x1a4dc0..0x1a4dd2 writes that request to node visibility at offset0x36. A native fixture executes show/hide/show and verifies visibility1/0/1. Its synthetic node/table is explicit; it is not an external admission test.

General CheckControl signals0x166/0x1fd are insufficient: in paired M observations,0x166 remains1 after the actual HUD request clears. N yields when slot4 is requested, its node remains visible, or the node/visibility is unavailable. It hides only TestBmp's two child nodes, keeps resource ownership and persistent binding, pauses updates in phase5, then resumes phase1 after clearance. No external STOP/START or focus cycle is used for yielding. Six compiled transition fixtures cover request-before-visible, visibility-after-request, unknown-node handling, resume and explicit STOP while yielded. Their native boundaries are modeled; the paired test below is the rendering evidence.

L failed its three-second state-discovery assumption. M demonstrates that an acknowledged START can precede the first widget tick; no state existed yet at discovery time. The new warning_client.py observes native factory state through boot without treating acknowledgment as successful custom rendering.

| Evidence | Result |
| --- | --- |
| M negative control | All50 stable active-warning samples differ from factory control; custom rendering covers the requested warning. |
| N automatic suppression | All52 stable warning HUD captures exactly match factory-only control. Thirteen independently decoded state snapshots remain phase5/frame0. |
| Cluster comparison | 49/52 stable captures match; three early startup captures differ by75,401 pixels. Those failures remain in the strict report. |
| Automatic resume | One sampled transition image, followed by160 consecutive exact full408×132 custom captures; no additional START. |
| STOP cleanup | Both final displays exactly match factory-only final displays. Both runs have the same1,687-pixel HUD drift from earlier startup baselines; that baseline is not an invariant cleanup oracle. |
| Execution | Paired emulators, read-only QMP observations, no debugger or per-frame host mutation. Original images and installed V1/V2 untouched. |

Independent report: outputs/v3-warning-yield-n-2026-12-02/scene/independent-warning-analysis.json. Factory control: outputs/v3-warning-control-n-2026-12-02. Negative control: outputs/v3-warning-observe-m-2026-12-02. Sources include analyze_warning.py, verify_cc_request.py, verify_cc_publisher.py and verify_yield.py.

The strict overall report remains **false** because the cluster mismatch is retained. This run proves initial-warning suppression and subsequent resume; custom rendering had not started before the warning, so it does not establish interruption of an already-running custom scene. It does not cover every factory warning, navigation/radio arbitration, maximum preemption latency, or vehicle deployment. The component still requires an isolated modified emulated application: no deployable non-flashing binding or volatile-loader admission has been established.

### Warning/interface evidence backup

Source checkpoint: `89d7388`. Four independently readable archives contain all4036 inventoried files, including failed comparisons, raw scene observations, builds and source. Extract all parts into the same directory. Duplicate full emulator images are omitted; exact originals and byte-checked patch manifests reproduce the isolated copies. All eight original image hashes were reverified.

| Part | Bytes | SHA-256 |
| --- | ---: | --- |
| [Drive part 1](https://drive.google.com/file/d/1Lhmyp4MI2UyCckzuUGOgRpcZ4h7rDKgF/view) | 92,684,071 | `ad5089d3c0d8434aeca438c1fd280d8d969b72591c60897e3c5ece8cb3987155` |
| [Drive part 2](https://drive.google.com/file/d/18hvzLa_5YorAegeybDafTjfTE21c7Pyo/view) | 94,056,752 | `eb788c55f45750e2c0a40d9a9f6a0a933e56e139849f68f7c1d2279f2fe7ffa4` |
| [Drive part 3](https://drive.google.com/file/d/1BxC3VsqO6ZSRT7xU5slwtiRYoMYhcfp-/view) | 93,987,541 | `240c3b9698ae5461aff5d23983acf7d6d1ea7e04cd4524ef368d1a3e866447ac` |
| [Drive part 4](https://drive.google.com/file/d/1_IGeleEdK6ww8nNoAg0jspzP7ib-uwtF/view) | 61,657,464 | `bdbf78497e885372e11482b4eabd34df3c99f1ed524e62cb4563da946efe8ef1` |

Drive metadata confirms each size and owner-only access. Combined local archive:342,385,762 bytes, SHA-256 `662ef688262f03ba4d433e922e3cca6864b5b611c7a949bdd711167f98acf837`. Later transport follow-up evidence is separate.


## Active refuel-warning preemption and transport follow-up

The isolated N component now encounters a new factory warning after custom rendering is established. The test substitutes one previously captured refuel NEW record into the emulated interprocessor SPI input. This is an emulator stimulus, not a head-unit binding interface or a deployable upload service. Actual input/output byte audits verify the replacement and checksums; unrelated traffic is retained. Native registration maps reason 4 to NEW, 5 to Repeat and 6 to P1Roll. The earlier reason-5 replay reached the receiver cache but did not request a new HUD warning; that negative result is retained.

In `v3-cc-proxy-refuel-preempt-2026-12-02`, three exact custom captures precede arming. The new warning pauses the component at frame 305 in 13 native snapshots. Of 53 interior warning captures, 52 HUD images and all 53 cluster images match the factory-only comparison. One onset HUD image still contains custom content (10,109 differing pixels). After withdrawal, one transition capture precedes 99 exact custom captures. STOP balances two allocations/two frees, leaves private ownership and GPU holds at zero, and both final displays exactly match the factory-only final displays.

**The strict result is false.** The onset mismatch remains unresolved; asynchronous screenshot export is a possible explanation, not a demonstrated one. The factory comparison proxy also omitted a final 16-byte idle line at shutdown. A bounded shutdown drain was subsequently added and a host-only delayed-tail test passes; this does not retroactively repair the paired run. No claim of universal warning priority or vehicle readiness follows.

Evidence: `outputs/v3-cc-proxy-refuel-preempt-2026-12-02/scene/independent-preemption-analysis.json`, paired `v3-cc-proxy-refuel-factory-2026-12-02`, and `outputs/v3-cc-transform-recovery-2026-12-02/native-cc-event-map.json`. Earlier passthrough, strict-transformer and reason-5 recovery runs are retained alongside the successful NEW stimulus. Source/config hashes are archived with the later emulator launches.

The deployment gate remains unchanged: demonstrate an admitted non-flashing consumer binding or legitimate volatile application loader, then qualify warning onset, navigation/radio coexistence, failure recovery and cleanup. Internal named-image helpers, OS resource registration and linked boot initializers are not substitutes for that admission contract. Physical receiver firmware and installed V1/V2 were not changed.


### Transport evidence backup

Source commit `34aa1dd` is pushed to `v2-ux`. [Drive transport evidence](https://drive.google.com/file/d/1X53gjvlNRHaAeF9SQMyqd8dNxcES4ZOJ/view) contains 9,389 files, including raw links, screenshots, native-state observations, source/config snapshots and retained negative results. Archive size24,206,987bytes; SHA256 `b8cff414f10dd5dcc0c8982f9eb68983a3a52e62c5066b9098956f681df8e695`. Drive metadata matches size and reports owner-only permissions. Eight original image hashes were reverified unchanged while packaging.

A subsequent host-only shutdown regression also passes after100ms idle before SIGTERM and a line arriving20ms afterward: both lines forwarded, no pending bytes/errors. This remains a host lifecycle test, not a replacement for the failed paired stream audit or warning-onset capture.


## Timed warning captures and deployment-first follow-through

The unmodified N research component was rerun with a new observation client that records the source PNG's timestamp and hash through a single open file descriptor. It retains the raw screenshot rather than treating the copied file's timestamp as a new rendered frame. The custom/factory pair is `outputs/v3-onset-timed-{custom,factory}-2026-12-02`.

Independent preemption analysis passes for this pair: 51 stable warning captures match, the custom counter pauses, 114 resumed custom captures are exact, both final displays match, private ownership returns to zero, and both saved transport streams pass the full audit. The shutdown drain therefore has paired-run evidence now. The earlier failing run and its onset mismatch remain unchanged.

The first active-request sample still contains a preceding exported image in both custom and factory-only runs. The custom warning PNG is exported about128.5ms after the first sampled request, versus89.7ms for the factory-only control; these are host observation/export offsets, **not measured receiver latency bounds**. Request and render capture are asynchronous. This comparison alone does not prove zero transient overlap or every-warning priority.

A further native-visibility observation run samples the component state and both custom node visibility bytes at every capture, retaining the original screenshots and timestamps. Its purpose is to distinguish hidden guest nodes from a still-visible custom scene; it changes no component or receiver code beyond the already isolated N research image.

Deployment investigation is the primary workstream. The new native CBS producer fixture tests259 inputs and shows that this raw-descriptor consumer is supplied fourteen compiled64×64 images by its stock producer. It is not a numeric uploaded-resource binding. See the non-flashing interface report; no car-deployable V3 or runtime loader is established.


The further run `v3-onset-native-custom-2026-12-02` has completed. All54 active-warning samples show phase5 and both custom node visibility bytes zero. The first active sample still exports custom frame282, but the native counter is paused at286 and that PNG was exported185.05ms before the request read. The next capture is the exact factory warning. Thus the captured onset discrepancy in this run is an older exported frame while the observed guest nodes are already hidden, not evidence that those nodes remain visible. `analyze_onset.py` verifies PNG hashes and reads the saved raw native state/visibility bytes independently of row labels.

The unchanged strict preemption analyzer also passes against the retained timed factory-only control:52 stable warning captures match,121 resumed custom captures are exact, ownership and transport audits pass, and both final displays match exactly. A shared retained control is used for this follow-up, not a simultaneously relaunched control. This is sampled evidence for the refuel-warning path; unsampled transition latency and universal factory arbitration remain unqualified. Neither original failing evidence nor the analyzer's boundary exclusions were changed to obtain this result.
