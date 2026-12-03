# J29 cluster and HUD video routing

## Receiver-owned consumer

The retained active-video receiver observation identifies the caller that updated the cluster PiP widget. At the first recorded update, the object pointed to vtable `0x5fea38` and the return register was `0x19dfa1`. A fresh check of the exact 008 application found that the dispatch loop checks the object's scene node and its parents, then calls vtable slot `+0x6c` at `0x19df9e`. That slot contains Thumb pointer `0x28f0c3`, matching observed update entry `0x28f0c2`. The same object accounted for all 1,090 recorded updates. Its parent chain ends at the right-hand cluster navigation node in `ki_3d`. This identifies the stock consumer reached in that boot. There is no observed HUD PiP object in that trace.

B009 selection is a separate step. V3's existing native dispatch fixture produced a 277 × 160 selection-0 request by delivering the registered destination event. The fixture ended with the switch pending. Neither an external event producer nor a HUD-bound video draw was observed in that case. A selection request alone cannot establish which compositor samples the pixels. [Receiver scene evidence](HUD-FULL-AREA-ACCEPTANCE-2026-11-30.md#navigation-video-scene-attachment)

## Stock compositor reads

The V4 route observer replays the unmodified GPU commands. It counts texture reads reached by a shader once per source/target pair per draw, and records render-surface copies in order. It checks both complete outputs against the saved captures at every marker. It introduces no replacement texture, underlay, destination override or modified scene.

In boot-02, all 62 framebuffer comparisons matched. Each of the 26 numbered interval captures had one new 1280 × 480 cluster display copy and zero new HUD display copies. The previous HUD picture remained available throughout. During initial map acquisition the HUD did redraw: the following events occur in receiver GPU order.

| Draw number | Observed operation |
| --- | --- |
| 2063 | The cluster draw sampled the map texture `0x02db3000` into `0x13fb0000`. |
| 2091 | The HUD scene surface `0x13f10000` was copied to the 480 × 240 intermediate texture `0x13e9ce80`. |
| 2092 | The HUD output draw sampled that intermediate into `0x13e11280`, followed by a copy to HUD display buffer `0x02397800`. |
| 2095 | The cluster again sampled the map into its own target. |

These are identifiers for this emulator boot. The map's cluster target was copied to alternating cluster display buffers. The observed HUD pass read its own intermediate. A GPU serving both displays therefore does not by itself supply a common video layer. V3's earlier alpha and coverage results remain applicable to the existing cluster draw. The full-width host underlay is a separate layout experiment. [V3 composition study](https://github.com/bryanmishkin/supra-native-hud/blob/4dbf0d6/docs/V3-V4-VIDEO-COMPOSITION-2026-12-02.md)

## Fresh paired receiver control

The emulator held the first map frame and changed simulated speed from 0 to 30 km/h. It then played all 26 frames at that speed, held the last frame and returned speed to zero. B009 requested cluster selection 1 at 460 × 237 once. All 28 control operations were acknowledged. The test kept the ordinary video format, header, draw order and receiver configuration.

| Controlled change | Cluster result | HUD result |
| --- | --- | --- |
| First map held, speed raised | 6,085 pixels changed in the instrument readouts | 1,138 pixels changed inside the speed digits. The HUD showed 31 km/h and kept the factory arrow. |
| Speed held, 26 map frames played | All 25 consecutive transitions changed, by 62,947–67,009 pixels each | One distinct HUD framebuffer over all 26 samples. |
| Last map held, speed returned to zero | 6,085 instrument pixels changed | 1,138 speed-digit pixels changed back. |
| Guidance withdrawn, speed zero | Complete cluster matched baseline | Complete HUD matched baseline |

The route observer matched all 66 independently rendered display captures in the fresh boot. At draw 2325 (speed up) and draw 3683 (speed down), the final HUD pass read the intermediate and copied to a HUD buffer. The preceding HUD scene draws sampled three texture bases, `0x150f4900`, `0x15102f00` and `0x15590500`. The map texture `0x02db3000` was sampled on 14 cluster draws per speed-change interval and on zero HUD scene or output draws.

Both speed transitions produced a new HUD intermediate and a new HUD display copy while the map remained active on the cluster. This directly addresses the possibility that a stale HUD frame hid the video. The observed HUD compositor read its own 480 × 240 intermediate on both transitions. V3 can reuse this pair of controlled redraws to recognize an actual HUD video consumer in future comparison traces. A meaningful positive result would connect the video source to the HUD scene or its intermediate and show a fresh HUD output changing with map content while the factory inputs are held fixed. Physical-car behavior and unobserved receiver states remain open.

## Stock cluster map geometry and instrument priority

The 008 cluster scene contains three rectangular panels using the PiP map shader. The first measures **414 × 220** in local scene units and is offset 9 units to the right within the navigation group. The other two measure **396 × 220**. The navigation group itself is translated by (387, 5, 0) and has unit scale. The scene records for the three panels begin at offsets `0x707c`, `0x74b4` and `0x78ec` in the decoded `ki_3d` scene. These values are distinct from the 460 × 237 negotiated input and 864 × 480 sampled texture.

At boot-02 draw 2407 the actual pre-projection vertices were (−207, −110), (207, −110), (−207, 110), and (207, 110). This matches the first panel's 414 × 220 geometry. Its projected bounds were x=829.14–1243.43 and y=134.92–355.08 in GPU coordinates. The GPU viewport covered the entire 1280 × 480 cluster. The small visible map is accounted for by the panel submitted to the GPU.

**Enlarging that panel at its existing draw position alters the primary speed readout.** In a host-side counterfactual, the same four vertices were projected to the four screen corners. The original map frame, UVs, shader, blend, draw order and subsequent factory draws were retained. A separate opaque-marker control repeated the experiment. Both widened draws reached both display edges. The stock control matched the archived cluster and HUD captures exactly, and all alternative HUD captures remained identical.

| Factory region | Saturated reference pixels | Changed by the widened recorded map | Changed by the widened opaque marker |
| --- | ---: | ---: | ---: |
| Primary speed | 1,546 | 1,546 | 1,546 |
| Tachometer sample | 3,908 | 0 | 0 |
| READY | 294 | 0 | 0 |
| Refuel warning | 2,457 | 0 | 0 |

The speed numeral remained discernible but its color changed. The ordinary draw trace shows the last change to any sampled speed pixel at draw 2406. The map was drawn next. The tachometer, READY and refuel regions received later factory draws. This accounts for why enlarging the existing panel fails the speed-priority criterion, while the earlier experiment inserting the map before the factory foreground preserved it. The comparison covers one stationary gauge state and one existing warning. Stock selection of a full-width layer behind the primary speed readout and a live CarPlay source remain open.

Run `tools/v4/check_cluster_map_geometry.py RENDERER BOOT_02 OUTPUT` to repeat the GPU controls. Add `--scene-inputs DECODED_008 PACKAGE_READER` to check the serialized panels with the retained `audit_composition.py` package reader. The program verifies both logical package hashes and the original GPU trace hash. No receiver assets or firmware are changed.

## Display channels during stock map playback

A fresh offline 008 boot recorded writes made by the guest to both emulated image processing units (IPUs). B009 requested cluster selection 1 at 460 × 237. All 28 control operations completed. The 26 cluster captures and 26 HUD captures from the numbered map sequence each matched their boot-02 counterparts pixel for pixel. Both displays returned to their own baselines after withdrawal.

| Stage | IPU1 serving the cluster | IPU2 serving the HUD |
| --- | --- | --- |
| Baseline | Channel 23 scans out the 1280 × 480 cluster at 5,120 bytes/row | Channel 23 scans out the 480 × 240 HUD at 1,920 bytes/row |
| Map active, including all 26 numbered frames | Channel 23 continues scanout. Channel 0 captures incoming video at 1,152 × 480 with 3,456 bytes/row | Channel 23 continues the same scanout |
| Transparent video held | Channels 0 and 23 remain enabled | Channel 23 remains enabled |
| Guidance withdrawn | Channel 0 switches off. Channel 23 remains enabled | Channel 23 remains enabled |

The i.MX display-driver definitions name channel 23 the synchronous background and channel 27 the synchronous foreground. Across the entire captured boot, neither IPU enabled channel 27. The board models the two channel-enable banks with zero initial values. Recording began before guest startup. The second bank received no enable writes. This describes the configuration the emulated receiver programmed during this run. It is not a physical display-bus capture.

**Capture-to-display address match.** In all 26 motion intervals, the GPU's 864 × 480 video sampler read the same buffer programmed for IPU1 channel 0. The GPU address was `0x02db3000`, and the recorded GPU memory base translated that to `0x12db3000`. Both shapes account for 3,456 bytes per row. The two GPU display buffers for the finished cluster translated to `0x1189b000` and `0x11af3000`; the HUD pair translated to `0x12327000` and `0x12397800`. Those pairs matched the corresponding channel-23 buffer addresses observed across the run. Addresses are specific to this boot. File-backed emulated capture remains the upstream boundary.

**Implication for wallpaper.** At the start of boot-02's first numbered map interval, the first two cluster draws cover only the speed numeral and unit regions. Draw 2407 adds the map panel. Downstream, the already-composited cluster is itself the background scanout. The observed path supplies no independently active map plane underneath the gauges. A stock candidate must demonstrate either an earlier GPU composition step or a different display-plane configuration while preserving speed and warning priority. The evidence does not exclude either in unobserved modes.

For reproduction, add `--record-display-registers` to the existing offline file boot, render its captures, and run the route observer with that boot's trace SHA-256. Then run `python3 tools/v4/check_display_planes.py "$RUN" "$PLANE_REPORT" --gpu-routes "$ROUTE_REPORT"`. Stage boundaries are recorded host log byte offsets; the address-pair comparison uses the full run. Log SHA-256: `449f5e86d8524c975104f51a958f6ba1e42f263ca9e1076c5ebc21c94d57ccba`. GPU trace SHA-256: `0ba23226f80533f291cd845a0864cee996996eb96801c7a43c664e56f12a554b`.

## The 2D cluster navigation resource uses a full-width document

The 008 NAND graphics package contains a separate 2D resource named `Imports#ki#ki_Navi#ki_NaviPiP#ki_NaviPiP`. Its `DocumentView` is 1280 × 480. The two bitmap children occupy a small area on the right at their serialized positions and scales.

| Resource record | Position (x, y) | Scale | Dimensions |
| --- | --- | --- | --- |
| Document view at `0x5c` | | | 1280 × 480 |
| Placeholder at `0x180` | 829, 125 | 1 × 1 | 8 × 1 |
| Mask at `0x278` | 829, 125 | 1 × 1 | 393 × 220 |

The placeholder and mask sizes each match the header of the bitmap referenced by that child. The children share the top-left coordinate of the observed motion changes in the GPU replay. The loaded 3D navigation panel measures 414 × 220 and uses these same two bitmap names. The coordinate match supports a common right-side layout. It does not establish that the 2D document rendered a captured frame, that the mask defines every visible video pixel, or that the receiver can bind the live source to the full document.

Run `python3 tools/v4/check_cluster_2d_map.py "$DECODED_008" "$PACKAGE_READER"` to read the view, child records and bitmap headers from the pinned package.

## What draws first on the cluster

V3 identified the scene before the speedometer as an open routing question. V4 replayed the unmodified GPU commands for three paired 008 boots. The checker records the color and the projected vertex bounds of the first draw that consumes each cluster color clear. It compares both final framebuffer images to the original images at every saved marker. [V3 coordination note](https://github.com/bryanmishkin/supra-native-hud/blob/bceedda0bfa703457e6042300ddd172baf24b0a9/docs/V3-OFFLINE-ENGINEERING-2026-12-03.md#external-video-and-hud-routing)

| Receiver run | Cluster color clears | Matching cluster and HUD captures | First draws spanning both cluster edges |
| --- | ---: | ---: | ---: |
| Recorded map, fixed instruments | 102 | 62 | 0 |
| Speed raised and returned | 126 | 66 | 0 |
| RPM raised and returned | 362 | 66 | 0 |

All 590 color clears used zero (transparent black). In 580 cases the next geometry covered an approximately 79 × 89 rectangle in the speed readout region. Its left edge was x=135.139 on 528 draws and x=85.103 on 52. Seven first draws spanned x=674.253–1281.259 and three spanned x=980–1026. None reached both x=0 and x=1279.

The full-width host replay puts map pixels at this clear, before the factory geometry. In these stock runs the receiver supplied a clear color there. The first draw supplies no full-screen image surface to substitute. This check does not classify every later draw or rule out another factory scene or display mode. The separate HUD intermediate and the cluster video sampler remain as described above.

Run `python3 tools/v4/check_first_cluster_draw.py "$VIVRENDER" "$RUN" "$TRACE_SHA256"` against each retained trace. The trace digests for the fixed-instrument and speed runs appear above. The RPM trace digest is `bc1164c8c34b9608c1f72e21cbc019f03bc80884721782fb01d3162d369d75fc`.

## Later draws on the cluster target

Across the same three boots, **zero of 14,057 measured 3D GPU draws into 1280-pixel-wide targets reached both edge columns**. This extends the clear-time check through all later instrument and map draws. The widest projected vertex bounds intersected 605.747 pixels of the 1280-pixel display. In these runs, replacing the image sampled by any one existing draw while retaining its geometry cannot produce edge-to-edge wallpaper.

| Receiver run | Measured draws | Widest horizontal span within the display |
| --- | ---: | ---: |
| Recorded map, fixed instruments | 2,383 | 605.747 px |
| Speed raised and returned | 3,067 | 605.747 px |
| RPM raised and returned | 8,607 | 605.747 px |

The checker uses the indexed vertices after the stock vertex shader and viewport transform. A draw qualifies as a candidate if its bounds include the centers of both edge columns, x=0.5 and x=1279.5. All measured bounds were finite. These bounds overestimate possible pixel coverage when triangles are clipped, culled or transparent. They do not measure a union of multiple draws. Color clears, display copies and IPU scanout are separate operations. The earlier IPU trace shows the channel-23 background already carried the completed instrument image in the measured configuration.

The checker above now produces per-stage draw counts, maximum spans and any two-edge candidates alongside the clear-time measurements. All 194 saved framebuffer comparisons passed in the expanded check.

## Which factory layout the three GPU runs cover

The fixed-instrument, speed and RPM tests exercised **one navigation layout under three instrument conditions**. The results do not establish what Sport, another coding variant or a different firmware build displays.

The two pinned 008 graphics packages contain these top-level window descriptors. In each case the window references one render target, and that target references the same window by name.

| Factory window | Dimensions | Render target | Scenes and camera names referenced by the target |
| --- | --- | --- | --- |
| KOMBI | 1280 × 480 | `RenderTarget_ki` | `ki_2d` lists `camera_ki_2d` and `camera_ki_2d_safety`. `ki_3d` lists `camera_ki_3d`, `camera_ki_3d_ClearColorBuffer` and `camera_ki_3d_LdmInfo`. |
| HUD | 480 × 240 | `RenderTarget_hud` | `hud_2d` lists `camera_hud_2d`. `hud_3d` lists `camera_hud_3d` and `camera_hud_3d_ClearColorBuffer`. |

These paths identify the scenes used by the packaged targets. The camera names alone establish neither draw order nor warning priority. There is no separate map-specific window descriptor in these two packages. An alternative mode could still use the same target with different scene state. The retained Supra emulator controls expose ignition, speed and RPM, and supply no driving-mode selector.

The 2D map checker in this report now verifies the window-to-target references and lists the camera paths in addition to the map bitmap placements.

## Handoff for the G30 Mid 3318 comparison

V3 reports verification and decoding of Mid 3318 version 005_012_002. V4's paired J29 runner used separate per-run state, host QEMU, an anonymous UNIX datagram socketpair for the virtual Ethernet connection, and a file-fed graphics input. The stock receiver's input buffer, the corresponding GPU texture read, and the final display copy can be checked independently. The relevant V4 files are [the paired runner](../tools/v4/file_boot.py), [the GPU route observer](../tools/v4/trace_display_routes.py) and [the IPU checker](../tools/v4/check_display_planes.py).

**Mid recipe difference.** In retained HMIEmu revision `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`, the family registry lists video for G30 Mid. We called the actual Mid and Supra graphics environment builders with the same example video-file path and inspected their runtime port lists without starting either guest.

| Recipe | Runtime ports | Graphics process with a video-file path supplied |
| --- | --- | --- |
| `supra_mid` | power, CAN, SOME/IP, video | Sets `MINIDIG_CAPTURE=<file>:1` and `MINIDIG_CAPLIVE=1` |
| `g30_mid` | power, CAN, SOME/IP | Sets neither capture variable |

The stock Mid runner can therefore produce control-plane evidence without having connected the file input used by V4. For the `PiPNaviHUD` / `HmiNaviHg_DisplaySink_RequestHUD` comparison, verify the Mid-specific input using two distinguishable frames before interpreting a blank HUD. Then follow the changing pixels through a HUD texture read and a fresh HUD framebuffer copy. The J29 control showed a cluster texture read while the redrawn HUD sampled its own intermediate. Mid's physical routing, memory addresses and buffer geometry remain independent measurements.

### G30 Mid trial 1 compared with the J29 positive control

V3 booted the exact Mid 3318 `005_012_002` with matching companions and supplied a type-2 video attachment. V4 independently checked the retained result, graphics log and A/B framebuffers from `outputs/v3-bmw-mid-paired-2026-12-03/trial1`.

| Observation | Exact BMW Mid, trial 1 | J29 recorded-map control |
| --- | --- | --- |
| B009 request | Selection 1, 460 × 237, scale 1 after subscription. All 109 recorded transactions returned status 0. | Same selection, size and scale. |
| IPU1 channel 0, incoming pixels | Four writes to the first channel-enable bank. Three enabled display channel 23. None set capture channel 0. V3 reports explicitly enabling the file-input environment for this trial. | Channel 0 enabled during map playback. Its buffer matched the GPU video sampler through all 26 motion intervals. |
| Rendered output | Between active A and B, zero RGB pixels changed on the 1280 × 480 cluster or the 800 × 480 HUD capture. | The stock cluster panel changed with the supplied recorded map frames. |

Mid trial 1 establishes a receiver-issued cluster selection. The first observed difference in this comparison occurs between that selection and capture-channel activation. It does not identify which graph condition controls activation or demonstrate selected HUD video. V3 owns the close-maneuver follow-up. Mid result JSON SHA-256: `e77c58f8134c457d34348f2c3fb3b423378e92e6c3e4596bcddc2c3a31ef2a8c`.

### J29 capture-control publisher corresponding to the Mid question

In the pinned J29 008 application, action ID `0x289` (Thumb pointer `0x2a7087`, instruction address `0x2a7086`) supplies value 1. Action ID `0x28a` (pointer `0x2a708d`, instruction address `0x2a708c`) supplies value 0. Both branch to `0x1a6744`, which passes the byte and signal **0x126** to the publication routine at `0x191178`. This identifies the immediate J29 producer for on and off. The numeric signal and addresses are build-specific.

| Evidence | What it establishes |
| --- | --- |
| J29 action dispatch | The retained read-only trace `hud-profile-action-dispatch-2026-12-01/annotated-trace.json` records the native dispatcher selecting the on-action pointer during a boot that exercised the external stage-14 model-7 and road-control sequence. The trace does not uniquely attribute that action to one network message. The ID-to-pointer lookup is in `hud-external-state-dispatch-2026-12-01/dispatch-summary.json`. |
| Subscriber behavior | In `hud-stage-publication-consumers-2026-12-01/pip-control-native.json`, the callback at Thumb pointer `0x3fd8d1` takes value 1 through capture control at `0x427594` to start at `0x10e91e`. Value 0 reaches stop at `0x10ecb0`. This fixture models an already-created capture thread and intercepts publication delivery. |
| Independent positive boot | The file-fed J29 run recorded a write of `0x00800001` to IPU1 register `0x008004`, enabling capture channel 0 alongside scanout channel 23. The GPU sampled that capture buffer. The action dispatch and register write were recorded in different runs. |

The action addresses above were checked by read-only Thumb disassembly with image base `0x10000` and application SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`. This supplies a J29 counterpart for V3's Mid signal `0x11a` lead. The external trigger for Mid remains V3's investigation. [Archived J29 callback evidence](HUD-FULL-AREA-ACCEPTANCE-2026-11-30.md)

### G30 Mid diagnostic with APIX selected before model binding

V3 reports that setting the diagnostic link selector to APIX before binding the navigation model let the factory statechart start capture in the exact 3318 build. The retained boot normally selects OABR. V3 reports no direct capture-start call in this run. This is a debugger-assisted link configuration and establishes a diagnostic positive control.

V4 compared the saved 1280 × 480 RGB cluster images in `v3-mid-capture-condition-2026-12-03/apix-before-binding-06`. From card A to card B, **37,480 pixels switched from red-dominant to blue-dominant**. Their bounding rectangle was x=828–1086, y=134–282 inclusive. The count requires red minus blue greater than 70 on card A and blue minus red greater than 70 at the same pixel on card B, using signed arithmetic. Across the complete images, 42,766 pixels differed. The color-specific count isolates the supplied artwork more precisely than counting every display change.

The saved session result records B009 selection 1 at 460 × 237, scale 1, cleanup acknowledged and exit 0. The changed card region was on the right of the cluster. This comparison supplies no full-width or HUD delivery result. Mid trial 1 reached the same selection with zero changing A/B pixels, so the selection alone cannot distinguish the two outcomes. The remaining J29 question is the stock path from CarPlay video to a full-width surface. Mid result JSON SHA-256: `f303a3476478158b92648bea6b7724a7317864c04478ac55d6e17f6d5aca4f76`.

### G30 Mid diagnostic delivers supplied cards to the HUD

In V3's separate `hud-baseline-07` run, the receiver requested cluster selection 1 (460 × 237), HUD selection 0 (277 × 160), then cluster selection 1 again, all at scale 1. V3 reports using a debugger-assisted configuration for navigation availability, HUD installation, APIX and projector display-on. Stock external activation remains unverified.

V4 compared the saved 800 × 480 HUD captures. Between the two active cards, 42,195 RGB pixels changed inside x=402–678, y=161–314 inclusive. Of those, 37,070 switched from red-dominant to blue-dominant, using the same 70-level channel-difference criterion as the cluster trial. The factory 41 km/h readout remained visible, with identical numeral and unit pixels in the two active captures. The session recorded cleanup acknowledgment, zero errors and exit 0. The cleared and original black baseline PNG files had the same SHA-256, `7660865a06c5f52b87f9a33578d5ed81143eeb38f02c7a5cb5c6f4dc35a95502`.

This gives V3 an observed Mid HUD pixel-delivery control for the Supra counterpart investigation. The V4 full-width CarPlay cluster route is still open.

### Supra 008 transfer after the Mid HUD positive control

V3's offline `supra-transfer-09` run exercised capture on the Supra with the factory HUD active. V4 checked the saved session result. All 22 transactions returned status 0. After subscription, B009 issued exactly one request, for cluster selection 1 at 460 × 237, scale 1. Cleanup was acknowledged and the process exited 0. In the right-hand cluster crop x=830–1079, y=135–279, card B had 15,360 pure-red pixels. The factory HUD also redrew. V3 observed its speed and guidance arrow, with destination signal `0x1ee` staying at zero. This run showed supplied artwork on the cluster and produced no HUD selection or full-width cluster binding. Session result SHA-256 `2c6b53a351e7e8d34ca2a1fe64c39e779e31558596cadef00aefc699e3a07b16`.

V3 traced the Mid HUD switch to action 517 publishing `0x22c=1` and the return to cluster to action 516 publishing `0x22c=2`. The decoded Supra 008 chart lacks that Mid switch, its actions and its named HUD video consumer. Supra retains the downstream `0x1ee` callback.

V3's GPU replay of Supra run 09 recorded 398 video shader samples covering 388 distinct source frame IDs. Every sampled ID, plane and first pixel matched the source log. The supplied video texture `0x02db3000` fed only the cluster target `0x13fb0000` in this run. The HUD independently rendered 51 and 41 km/h and a factory guidance arrow. This locates the remaining V4 gap after capture: a stock binding from the video to a full-width cluster background.

In the Mid diagnostic control (run 10), both capture buffers fed HUD target `0x19419000`. V3 recorded 827 shader samples across 424 distinct source frame IDs, 826 HUD resolves containing supplied artwork, and 44 red/blue alternations. CPU replay and accelerated live captures differed by at most one channel level on 963 pixels. In run 11, withdrawing the artwork restored its entire region to the factory baseline, with five one-level differences at the factory speed graphic. In run 12, the final HUD matched the original black frame pixel for pixel after the native shutdown delay. These measurements establish Mid HUD delivery under the diagnostic configuration. Stock external activation and a full-width Supra surface remain unverified. [V3 capture, GPU and cleanup evidence](https://github.com/bryanmishkin/supra-native-hud/blob/ac50888bb045793eec9b64162d9560eb12ab2dad/docs/V3-MID-CAPTURE-AND-HUD-2026-12-03.md)

V3 also owns the full 408 × 132 HUD alternatives, exact BMW firmware acquisition and six-service receiver caller audit. Its corrected composite create/apply entries (`0x32ed3c` and `0x32f4ac`) are reachable through named-provider slot `+0x104`. The external named-resource producer remains unidentified. The head-unit temporary package administrator controls process lifecycle. Neither result establishes an image source for V4. V4 tracks stock B009, IPU and cluster-surface findings here. [V3 coverage audit](https://github.com/bryanmishkin/supra-native-hud/blob/v2-ux/docs/V3-EVIDENCE-COVERAGE-AUDIT-2026-12-02.md)

V3 resumed from `ab5bd9e` with two open leads: alternate stock Supra 008 producers of destination signal `0x1ee`, and the source and consumer of the Mid OABR serialized embedded graphic. V3 owns both investigations, including the targeted High `005_010_007` and RR008 comparison. V4 retains CarPlay input and full-width cluster surface binding. [V3 handoff revision](https://github.com/bryanmishkin/supra-native-hud/commit/ab5bd9e5976002d92fdf8af64d7931c211212ecc)

### External bitmap comparison

V3's exact BMW Mid `005_012_002` emulator rendered six successive externally supplied B006 type 11/tag 12 bitmaps on the cluster in run 10. The cluster run used no debugger. Run 11 showed six updates on the HUD after diagnostic coding and projector setup. Both GPU replays recorded zero CSI video shader samples. Both runs removed the two test resources, and the final run 11 HUD matched its original black baseline. This is evidence for an external bitmap interface on Mid.

In Supra 008 run `supra-admission-05`, the upload returned decimal 40 (`0x28`) and the resource query returned absent both before and after it. V3's static comparison also found that the High `005_010_007` and RR008 Guidance predicates exclude type 11. Only the Supra result here has a matched rejection from a running receiver. The verified Supra video result remains the right-hand cluster region. Evidence archive directory: `outputs/v3-oabr-graphic-2026-12-03`. Mid acceptance metrics SHA-256: `0538dadb49dfb8f5e7843dba6b589f237b708d9aad6d626ff877727c4f0f3b02`.

## Reproduction

For the original retained boot, run `tools/v4/trace_display_routes.py VIVRENDER_DIRECTORY BOOT_02 OUTPUT_JSON`. The default trace hash pins the original boot. The receiver caller check used the retained active PiP observation in `hud-pip-active-2026-11-30/report.json` (SHA-256 `a622896dd0163dc5b37483de6679010b7573f4a695046a157fd628d8f1dbbe71`) and the decoded 008 application (SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`). The callback and caller observations came from a separate receiver boot from the GPU recordings.


To repeat the independent control in a new private run directory, use the original motion input manifest. Both emulators run locally with an isolated virtual cable.

```sh
python3 tools/v4/file_boot.py "$PROJECT" "$RUN" --inputs "$MOTION_INPUT" --hud-redraw-control
python3 tools/v4/render_markers.py "$HMIEMU" "$RUN"
python3 tools/v4/compare_rendered_sequence.py "$RUN"
python3 tools/v4/trace_display_routes.py "$HMIEMU/hmiemu/run" "$RUN" "$REPORT" --trace-sha256 "$TRACE_SHA256"
```

The fresh run's GPU trace SHA-256 was `5a7a1285c86d49d5d73a49a4ac2fb895e10705eb4d76da5ae72e89f5cec62408`. Supply the digest of the actual new trace for a separate run. Boot timing and surface addresses can vary.
