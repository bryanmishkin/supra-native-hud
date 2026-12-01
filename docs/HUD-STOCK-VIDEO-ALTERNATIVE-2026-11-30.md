# Stock video alternative — 30 November

The owner requires unchanged receiver firmware. This investigation uses existing interfaces and a separate head-unit producer. No receiver patch, flash, coding change, V1 replacement, or emulator boot patch is admitted. The car is disconnected. A custom larger-canvas car test is not yet ready.

## New upstream evidence

[G30 HUD report](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/issues/226#issuecomment-7143552185) describes map video moving to the windshield when HUD navigation is selected. [PR232](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/pull/232) now contains HUD support added after our old cluster-only reference. Audited head: `bd60955c35b3a3655a23dcb2eedf64581f563b70`; HUD addition: `677208b11b5cf64c9446bffa412dcadb91da8e8a`. The report is G30 evidence, not a Supra result.

The producer accepts genuine DisplaySink selection 0 and uses 277×160 HUD content. It does not force selection 0. The receiver sends the selection; the producer echoes it. G30's 800×480 descriptor and packaging must not be assumed valid for the Supra's separately measured admission contract.

The new HUD metadata uses plane 0, configuration 1 and context `0x00000fa1`; cluster map uses plane 1, configuration 0 and context `0x00000fa2`. Our earlier Supra day producer already used plane 0 but configuration 0 and its maneuver context. This difference alone does not justify repeating the failed car trial.

## Exact 008 replay

`tools/verify_hud_video_metadata_008.py` executes the full native metadata callback. Twenty-four combinations cover desired HUD/cluster, both planes, both configurations, and own-maneuver/G30-HUD-map/G30-cluster-map contexts. Every case is repeated with the same picture counter.

Notification occurs only when metadata plane matches the independently selected destination. Configuration and context do not select the HUD. Destination remains unchanged in all 24 cases; duplicate pictures produce no notification. Native counter update and comparison execute. Metadata retrieval, logging and notification delivery are intercepted; destination and ready state are synthetic. This is not an external selection or rendering proof.

Additional exact-008 state-machine replay, archived privately, runs six APIX/OABR metadata transitions. HUD metadata can hide cluster guidance; this does not establish a HUD bitmap attachment. The eight-case `verify_hud_perf_commit_008.py` replay proves callback guards, A/B buffer swap and local cache-pointer publication. Its event is invoked locally, not derived from an external command.

## Independent reference

[HMIEmu](https://github.com/st1ng/HMIEmu), inspected at `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`, reports G30's HUD switch but only cluster PiP on its Supra 006 model. Supra HUD navigation/PiP remains unresolved there. Our 008 symbol audit also did not find the named G30 switch; that does not prove all equivalent implementations absent.

The original upstream review concerned the006 model. Subsequent work runs paired008 with an unchanged graphics application, but emulator boot adaptations, a function-processor timing adaptation, synthetic coding and synthetic projector memory remain present. Its negative results do not establish identical behavior on the car. See the current fidelity audit below.

## Targeted verification

The owner does not use stock navigation and cannot supply this observation from memory. That is not a blocker on offline work. No new trip is requested for it. The investigation is now focused on the already demonstrated A102 TestBmp surface, rather than additional navigation observations.

If stock windshield video exists, capture its startup/transition with the existing bounded passive capture tooling, while parked and using normal factory controls. Record sink selection, dimensions, matching completion, metadata and both displays. Start capture before the transition; silence after an established route is inconclusive. Do not create a custom producer, send a guessed destination, change coding or repeat factory patterns. Restore normal navigation/HUD settings, stop navigation, verify normal displays, verify unchanged V1 files and visible updates, and collect the capture runner's cleanup receipt.

A genuine Supra HUD selection and matching frame contract are required before admitting a separate performance-image producer. That later test must present A then B, preserve factory priority, stop after a fixed interval, remove only its owned graph/resource/window, and verify V1 restoration. It is not ready yet; the new source and metadata replay do not bypass the missing selection evidence.

## Offline reproduction

Use the existing analysis environment with Unicorn, Pillow and NumPy and private decoded `5ffc-49800000.bin`, SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`:

```sh
python tools/verify_hud_video_metadata_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/video-metadata-native.json
python tools/verify_hud_perf_commit_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/native-commit.json
```

Both tools hash-check input and perform no network operations or firmware edits. Private generated tables, captures, firmware and archives stay outside GitHub. Installed V1 remains unchanged.

## Follow-through and focus correction

`verify_hud_sink_lifecycle_008.py` executes the native destination callback, real vtable/thunk, sink request sender, acknowledgment validation and return to cluster. A synthetic local HUD request produces 277×160 selection 0; wrong/failed acknowledgments leave the pending request unchanged; the matching acknowledgment completes it. Returning through the local policy produces 460×237 selection 1. Unsolicited acknowledgments do not request a new sink. Transport/publication/OS boundaries are intercepted. This closes a downstream protocol question, not the external activation gap.

A port-filtered audit of 54 distinct retained PCAPs preserves original packets and avoids discarding B009 evidence because another TCP flow has gaps. All observed selections remain cluster selection 1; no windshield selection was found. Sources and derived captures are retained explicitly; counts are not independent trips. The result does not prove stock HUD video impossible.

## Resumed external selection experiments

The full-area objective remains active. A missing selection command is an unresolved implementation question; it does not by itself establish that offline experiments require owner input.

A bounded paired-008 cold boot tested four external Guidance/DisplaySink cases: subscription before versus after graph activation, each at 69 m and 461 m. All four requested selection 1, 460×237, scale 1. The run recorded 81 acknowledged Guidance transactions. No performance video frames were transmitted, no destination was forced, and every attempted descriptor was removed with an acknowledged absence check and no recorded cleanup errors. The four cases ran sequentially in one boot, with graph withdrawal and subscription release between cases; they are not independent cold boots. This rejects the tested subscription-order/threshold combinations as sufficient, not every possible activation sequence.

The final two cases returned pixel-identically to their respective pre-case snapshots on both displays. Earlier snapshots differ during startup/settling, so a four-case universal visual-cleanup claim is not made. The final HUD screenshot shows the normal zero-speed display. Original graphics firmware still matches its pinned 008 hash. No vehicle connection or installed V1 change occurred.

Private reproduction and evidence are retained in `hud-selection-order-2026-11-30`: the external client, bounded boot driver, requests/responses, four-case report, screenshots, visual comparison and verification receipt. This is a selection experiment, not a performance-HUD rendering proof or car kit.

Producer-side tracing also located the captured controller's HUD-only initialization routine at `0x6dde60`. It checks connection state and display configuration before constructing a communicator, then initializes it through virtual slot `0x20` (`0x77c4a0`). The observed initial calls go through `0x777140`, which constructs local instance records and queues them through `0x771f18`; this is not itself an external sender. Its virtual slot `0x34` resolves to the instance-name mapper at `0x77969c`. These initialization edges are static call-chain facts; the queue consumer is classified and partly executed below. Its HUD-related name is not enough to assume applicability to the Supra Ethernet path or justify changing vehicle coding.

That queue's callback resolves to `0x774568`, which forwards to `0x946c04`, the HUDTerminal create-instance handler. Its call sequence sets the session and three fields before invoking the imported CHB method `sendAck`; it is the MOST HUDTerminal command layer, not a B006/B009 sender. `verify_hud_terminal_create_boundary.py` now executes the native handler for four success/failure and flush/no-flush cases. It verifies field forwarding, pending-call storage on success, optional packetizer flush only on success, and failure completion. Serialization, transport, pending-call storage, completion and logging are observed/substituted boundaries. This is head-unit control-flow verification, not a real terminal connection or receiver rendering test.

The existing [MOST observation](MOST-CANVAS-LIVE-2026-11-19.md) found no advertised 82/00 terminal in its bounded registry/header window. This does not prove universal absence, but it supplies no admitted Supra endpoint for this initializer. The HUD-only label is therefore not evidence of a missing Ethernet activation command. No car probe or coding change follows from this branch. The separate RIC producer path and the receiver's external asset binding remain the relevant unresolved routes.

The owner correctly redirected the work to the morning's successful path. Exact008 TestBmp resolves the grid selector 0x5c and measurement selector 0x5d to factory names in its 25-entry table. Its bitmap branch calls the named provider at object+0x10, lookup slot+0x6c and release slot+0x74, then assigns the bitmap brush at 0x2141e2. This is the relevant larger-surface consumer. Numeric uploads are a different registry. The remaining target is an external, owned load into this named provider—not another video header, factory pattern or canvas visibility check. The internal asset list is populated by the startup asset loader and published through local events; these local pointer-bearing records are not external upload commands. No car command or custom-image readiness is inferred.


## Current emulator fidelity and active selection snapshot

A read-only disk audit confirms that both008 boot copies of the graphics
application match the pinned input. The function-processor image does not:
its emulator setup changes timing and coding data. The older setup report
is stale and omits the current menu-availability setting at offset12d935
and the later navigation-setting value at12d939. Current values and complete
differences are preserved privately; no emulator image was changed by this audit.
The projector memory remains generated stand-in data. No matching captured
vehicle coding block was identified in the searched local artifact filenames;
that filename search is not proof of absence from all archives.

A new bounded paired boot used the current disk configuration, explicitly
removed developer patch/forced-navigation environment switches, and sent one
external69m Guidance/DisplaySink sequence. A read-only debugger snapshot was
taken after activation and before withdrawal. The snapshot establishes:

- Guidance active, guidance level3, control and PiP readiness true.
- HUD navigation selected on, PiP control on and PiP status OK.
- Video metadata destination state remains Kombi; link type is APIX.
- Local destination signal1ee remains zero; the external request remains
  selection1,460×237,scale1. No performance video was transmitted.

This rules out the listed readiness flags being simply off in this case.
It does not identify the producer of a HUD destination request, establish
that APIX is wrong, or show which car configuration differs. The next trace
should connect destination policy and metadata state to their upstream
inputs, using this active snapshot rather than historical idle snapshots.
Do not toggle coding or force a destination to manufacture a positive result.

The diagnostic pause changes timing; this is not a black-box rendering
acceptance run. All21 transactions were acknowledged, the owned resource
was removed and checked absent, and cleanup recorded no errors. The emulator
exited normally after an explicit stop within its240-second watchdog.
Screenshots are retained, but pixel-identical visual cleanup was not checked
in this run. No vehicle connection, V1 change, or car-test readiness follows.

Private evidence directory: `hud-emulator-fidelity-2026-11-30`, including
current disk audit, active states/signals, external request/reply bodies,
runner sources, diagnostic output, and screenshots.

## Initial cluster request is a constructor default

`verify_hud_sink_lifecycle_008.py` now constructs a fresh sink with native
constructor `1a7bcc`, starting from sentinel-filled object memory. The
constructor sets requested selection to1, completed selection to2, and clears
the initialization/pending flags. Calling native connection handler `1a7d6e`
then sends selection1 at460×237 and publishes local completion value2 through
event2bc when its transport boundary reports success. This case does not call
the destination callback or prepopulate the sink's requested selection. The
existing request/change/acknowledgment/return cases continue to pass.

This changes the interpretation of the repeated external cluster requests:
they are consistent with normal initialization, rather than evidence that an
active policy evaluated HUD eligibility and explicitly chose against it.
The connection handler reads the stored requested selection; it does not
compute it from the navigation-readiness flags checked in the previous run.
The native constructor/connection test observes a synthetic transport-success
boundary, not a network handshake or rendered output.

The existing destination callback `2b7ecc` still requires local event1ee with
value1 to request HUD0 (277×160), or value2 to request cluster1. The active
external experiment left that local signal at0. The missing causal step is
therefore an external input that produces the later destination change.
Metadata-state names must not be assumed to be the upstream selector merely
because they describe the resulting destination. These findings do not prove
that every possible writer or configuration has been exhausted.
