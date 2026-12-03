# Supra V4 cluster map replay

The J29 008 instrument cluster rendered recorded Apple Maps motion in a fresh paired cluster/HUD emulator boot. The source contributor identified the recording as Apple Maps on a different vehicle's CarPlay cluster. The replay supplied stabilized map pixels to the emulator's negotiated 460 × 237 video input. It exercised the receiver through guidance startup, frame changes, and guidance withdrawal.

| Source | Receiver evidence |
| --- | --- |
| Apple Maps recording | 26 sampled frames spanning five seconds at 5 Hz. The closest matching source frame was correct for every receiver capture, with correlation from 0.99705 to 0.99920. |
| Google Maps photograph | One still, correlation 0.9824. The source photograph already contains ghosting. |
| Waze photograph | One still, correlation 0.9970. |
| Factory displays | Speed, READY and the refuel warning remained visible. Map frame changes affected zero HUD pixels. Both complete displays returned exactly to their own pre-session baselines. |

The source-side test used the Toyota S18T PSdZData 4.51.24 Full head-unit package SWFL 0000271a.007_095_001. An offline ARM emulator executed the stream-type dispatch instructions from its CarPlay library and stopped at the selected destination. Type 110 reached the screen setup branch. Type 111, used for an alternate screen, reached the default skip branch. All seven configured screen resolutions share a UUID and window name. Extra resolutions alone do not resolve the observed dispatch behavior. Matching these packaged bytes to the installed head unit, negotiating a live secondary stream with an iPhone, and verifying the physical transport are open.

## V4 goal

Display live Apple Maps, Google Maps or Waze from CarPlay as a full-width moving background behind the Supra’s factory gauges. Keep the tachometer, speedometer and warnings visible and give them drawing priority. Demonstrate the layout with recorded map footage on the J29 emulator, then verify each app live. Receiver firmware flashing is outside the project scope.

## V3 and V4 coordination

| Owner | Workstream |
| --- | --- |
| V3 on `v2-ux` | Stock full 408 × 132 HUD alternatives, exact matching BMW firmware acquisition, and the six-service receiver method and indirect-caller audit. [V3 evidence coverage audit](https://github.com/bryanmishkin/supra-native-hud/blob/v2-ux/docs/V3-EVIDENCE-COVERAGE-AUDIT-2026-12-02.md) |
| V4 on `v4-live-navigation` | Cluster background layout, CarPlay map sourcing, and evidence for the stock path from the B009 sink selection through video input to the cluster surface. New findings go in this report. |

V3 traced composite create (`0x32ed3c`) and apply (`0x32f4ac`) through named-provider slot `+0x104`. An external producer of named image content remains unidentified. The HU temporary-package administrator controls the lifecycle of registered processes. V4 uses those conclusions as inputs. Work stays offline and preserves receiver firmware and installed V1/V2.

### B009, IPU and cluster surface evidence

The [cluster and HUD surface-routing follow-up](V4-CLUSTER-HUD-SURFACE-ROUTING.md) records the receiver widget caller and the actual texture and surface reads when the HUD redraws during cluster video.

| Evidence boundary | Finding |
| --- | --- |
| Receiver-selected window | In V4 boot-02 the receiver requested B009 selection 1 at 460 × 237, scale 1. In V3’s capture audit all 24 decoded selections had the same dimensions and destination. The V4 run’s 28 acknowledged operations and image matches document the ordinary cluster window. |
| Emulated video input | In the retained QEMU board source, `ipu_frame` calls `ipu_capture` with the first camera port and IDMAC channel 0 enabled. The host file supplies pixels to the emulated IPU1 capture buffer. Physical HU-to-IPU transport and a live CarPlay source remain unverified. |
| New stock-render trace observation | In the ordinary boot-02 replay, each of the 26 numbered motion intervals contained one draw with an enabled 864 × 480 texture on sampler 0. Every such draw targeted surface `0x13fb0000` with a 1280-pixel stride. The same signature occurred 14 times in the initial hold, 13 in the final hold, 13 with transparent input, and zero in the baseline and cleared intervals. The address identifies a surface in this run only. |
| Visible extent and layout | Consecutive map frames changed pixels only inside x=829–1242, y=125–288 on the cluster. The texture dimensions and destination stride describe different stages and do not establish full-width coverage. The separate 26-frame host underlay demonstrates layout with factory foreground drawing. Stock guest selection of a full-width background remains open. |

To reproduce the counts, divide the retained boot-02 GPU trace at the ordered `markers.json` boundaries. Carry the sampler and render-target state across boundaries. At each draw, record enabled sampler dimensions, color target and stride. Count the 864 × 480 draws by interval. Compare visible bounds against the receiver framebuffer differences in `captures/sequence-comparison.json`. The GPU trace SHA-256 is `833994e6e88ea29275cefd5cc91785e346ab7fc045a069bae1013a262caf304b`, the marker file is `a3b236c211a9e9a9122d7ac03bec53c5678d5449701c1df50f2f771565d99d08`, and the inspected board source is `fff5537c5ba837da50d7c5d044d9cf508bdf0dd3fe9b9f49659173f486f2035a`.

## Full-width GPU replay

The emulator’s software GPU replay drew 26 frames from the recorded Apple Maps clip across the 1280 × 480 cluster. The harness placed the map behind one captured factory scene showing zero speed, the tachometer, READY and the refuel warning. It used a centered crop at 34% brightness. The original factory draw commands then painted the instruments over each source frame. This experiment introduces the map on the host side. Stock guest selection of a full-width map layer is still open.

- The map reached both edge columns in every frame. Every consecutive frame changed at least 516,323 pixels.
- In the four instrument and warning regions, all 8,205 saturated reference pixels remained identical on all 26 frames. Each HUD capture matched the factory baseline. Independent runs of the same scene with the map omitted matched both original displays exactly.
- The factory scene draws an opaque black rectangle near the center and a black backing behind the refuel warning. The test leaves the factory draw order intact. It covers an already-visible warning at one instrument state. The subsequent dynamic replay below tests startup warning onset and changing speed. Changing RPM and other alerts remain open.
- An earlier in-car marker reportedly filled the cluster. Its visible bounds and foreground order were unmeasured, so it is a lead for finding a stock route. [November 19 observation](GAUGE-CLUSTER-WALLPAPER-FINDING.md)

The tool checks the original GPU trace hash, then replays a fixed command range for each source image. Supply the directory containing vivrender.py, the original boot-02 directory, the extracted apple-maps frame directory, and an output directory.

```sh
python3 tools/v4/replay_cluster_background.py "$VIVRENDER_DIR" "$BOOT_02" "$APPLE_MAP_FRAMES" "$OUTPUT_DIR"
```

## Startup warning and speed changes over the full-width map

A second host-side layout replay supplied a different recorded map frame at each factory cluster clear. It replayed the entire speed-control trace from startup, including the first appearance of the factory refuel warning and the 0 → 31 → 0 km/h indicated-speed sequence. The ordinary gauge draws, their order, stock video session and HUD draws were retained. The 26 recorded map frames cycled as the cluster redrew; playback time here is measured in display updates.

| Observation | Comparison with original factory rendering |
| --- | --- |
| Before the refuel warning, cluster output 1 | Map pixels changed 18,255 of 19,241 pixels in the area where the pump icon, both text lines and their black backing subsequently appeared. |
| First visible warning, cluster output 2 | All 19,241 pixels in that area matched the factory control. The same full-area comparison passed after the warning settled, at 31 km/h, and after returning to zero. |
| Primary speed readout | All 1,546 saturated reference pixels at the initial settled zero and all 1,998 at 31 km/h matched their respective factory controls. |
| Full sequence | In 126 cluster outputs, every saturated reference pixel sampled in the speed, tachometer, READY and refuel regions matched the corresponding unmodified frame. The moving map changed pixels at both display edges on every cluster output. All 207 HUD outputs matched the control byte for byte in RGB. |

The warning area uses half-open screenshot coordinates (781,394) to (1052,465). Onset here occurred during startup. It does not establish priority for a new warning arriving later during driving, a sweeping tachometer, or any other alert. The host inserted this map before the original factory draws; the independently measured stock PiP path still requires another composition arrangement to meet the full-width goal. This test used recorded footage and made no vehicle or firmware changes.

From the repository root, run `python3 tools/v4/check_dynamic_underlay.py "$VIVRENDER_DIR" "$SPEED_CONTROL_RUN" "$MOTION_INPUTS" "$OUTPUT_DIR"`. The test pins the prior paired speed-control trace, compares the control at every saved marker and checks the complete warning interior at onset and the two speed checkpoints.

## Tachometer motion with a full-width recorded map

A fresh paired J29 008 emulator run held recorded Apple Maps footage while simulated engine speed rose to 3,500 RPM and returned to zero. The stock tachometer needle moved. B009 selected the usual 460 × 237 cluster input. Across 326 stock video draws the four projected edges stayed at x=829.135–1243.432 and y=134.925–355.082 in GPU coordinates (rounded to 0.001). Changing RPM exercised the instruments without moving or widening the factory map panel. The graphics package has a position path for the right-area parent group. Its presence does not show that a factory mode enlarges the map.

The same factory draws were replayed with the moving map behind them. In two regions enclosing the needle at its new positions, all 969 newly bright needle pixels at raised RPM and all 991 on return remained bright. Their minimum RGB channel differed from the corresponding stock pixel by 0 to +3 levels. The selection requires the previous stock pixel to be below 16 in all channels and the new stock pixel to be at least 128 in all channels. Comparisons used full-resolution RGB outputs before preview encoding.

In all 362 cluster outputs, every saturated reference pixel in the sampled speed, tachometer, READY and refuel regions matched the control. The map changed at least 399 pixels on each edge of every output compared with the factory control. All 214 HUD outputs matched the control. This run covers one RPM excursion, the existing warning and the recorded source. Native CarPlay-to-cluster wallpaper routing remains open.

![Three settled emulator frames with the full-width recorded map and tachometer at the initial, raised and returned positions](design/v4-recorded-map-tachometer.webp)

The preview cycles through three settled frames. The replay measurements include the intermediate outputs. Reproduce with `file_boot.py --tach-redraw-control` and the 26-frame motion input, then render the markers and run `check_dynamic_underlay.py` with `--trace-sha256` set to the digest of that boot. The retained GPU trace SHA-256 is `bc1164c8c34b9608c1f72e21cbc019f03bc80884721782fb01d3162d369d75fc`.

## What the packaged head unit reports to CarPlay

In S18T head-unit SWFL `0000271a.007_095_001`, the platform handler for the `displays` property returns one main-screen descriptor on its successful path. We traced the handler statically in the packaged `libconn_carplay.so`. We have no phone-side negotiation capture for this build.

| Check | Observed behavior |
| --- | --- |
| Platform display list | `AirPlayReceiverSessionPlatformCopyProperty` compares the key with `displays` at `0x39684`, creates an empty array at `0x396a0`, requests a descriptor at `0x396f4`, and appends it once at `0x39750` before returning the array. |
| Screen selection | The descriptor builder calls `ScreenCopyMain` at `0x59d00`. With registered screens, it reads index zero at `0xd5464–0xd5468`. Its fallback creates a default screen. |
| Destination in all seven packaged screen profiles | Each video URL targets window ID `1280` at origin (0, 0). The destination width and height match the selected profile. This includes the 1280 × 480 profile. All profiles share one display UUID. |
| Stream setup | Independently rerunning the native dispatch switch under QEMU sent type 110 to screen setup and type 111 to the default skip branch. |

Selecting a wider packaged profile changes the viewport on the same head-unit window. These paths supply no second CarPlay display descriptor or binding from that window to the J29 cluster. The recorded GPU replay remains evidence for the proposed layout. An independent stock route would need evidence connecting a video source to a full-width cluster surface while preserving instrument and warning priority.

### Where the head unit attaches the CarPlay video

The packaged QNX renderer consumes both settings from the screen profile. It uses `WindowName` when creating its window and `VideoURL` as the base destination for a multimedia-renderer video output. For the supplied profiles, the configured ID is `1280`. The graph also gives that output a window group whose name it generates at startup.

This is a static trace of `libconn_carplay_video_mmr.so` in the same SWFL. The extracted member is 27,560 bytes with SHA-256 `1760f9c6c6cefe1ce73fdb19fe7fb8b32ea8c19ce83cbc6f9042280fd17d3bbb`. Addresses below are ELF virtual addresses.

| Stage | Reproducible observation |
| --- | --- |
| Read the profile | In `CCarPlayVideoEngine::setCore`, the configuration lookups at `0x3ed4` and `0x3f48` read `Screen/WindowName` and `Screen/VideoURL` into private string members at offsets `0xd4` and `0x9c`. |
| Construct the destination | In `startGraph`, `0x42d4–0x4300` formats `cpvideogrp%d` using the value from `rand()`. The code beginning at `0x4334` takes the configured video URL, appends `&wingrp=` and the generated group, then stores the result at `0x4478`. |
| Create the window | `startGraph` calls `createWindow` at `0x4490`. That routine creates the group at `0x2dac` and passes the configured window name to `screen_set_window_property_cv` at `0x2ea0`. |
| Attach the media output | `startGraph` calls `startPlayback` at `0x47ec`. Its first attachment call at `0x3594` enters `attachOutput`, which passes the assembled URL and the literal output type `video` to `mmr_output_attach` at `0x33b4`. |

The head-unit trace now reaches a concrete media output. The receiver trace begins at a separately observed B009 selection and IPU input. A stock connection between those endpoints, the physical display assignment of this QNX window, and live app delivery remain unverified.

### Archived vehicle evidence for the CarPlay window

The installed head unit used the same window ID and group naming pattern seen in the packaged code. The November 19 head-unit log records an AVC1 input configured for 1280 × 480 at 60 fps. The multimedia renderer connected the hardware decoder's raw output through a queue to a screen writer, set the destination to window `1280` in group `cpvideogrp16838`, and reported playback success. The frame rate is a configured value. The log has no per-frame measurement or map app identity.

| Historical artifact | Observation |
| --- | --- |
| Nov 19, `canvas-binding-live-2026-11-19/height-mode-live/system-log.txt` | Two graph starts. The window URL appears at lines 3446 and 7922. Lines 3550 and 8021 report successful play. The display origin is (0, 0) and the viewport is 1280 × 480 in both starts. |
| Earlier logs | The same output URL and play result occur in `v1-car-validation-2026-11-16/restart-slog.txt` at lines 2891 and 3036, and `v1-repeat-cold-failure-2026-11-17/ten-minute-boot/restart-after-probe/slog.txt` at lines 5724 and 5828. The repeated group name alone cannot identify a specific session. |
| Nov 18, separate LayerManager snapshot | `pip-layer-car-2026-11-18/followup/surface-1280.txt` shows ID 1280 with a 1280 × 480 destination, zero visibility, zero frame/draw/update counters and no assigned layer. The contemporaneous `router/processes.txt` identifies its creator PID as Connectivity. This snapshot was taken separately from the playback records and cannot establish the window's state during playback. |
| Nov 19, companion network capture | V3's existing capture inventory records zero decoded B009 selections in `height-mode-live/recording-a951a080/traffic.pcap`. This capture supplies no binding between the playback graph and a selected cluster input. |

To reproduce the comparison against the retained private evidence, match the SHA-256 values below and inspect the logged lines and capture-inventory entry. The shared report omits raw system logs.

| Artifact | SHA-256 |
| --- | --- |
| Nov 19 head-unit log | `ae7112a2bee0650f8cb26e69e384de055dc816ea25e2732a2315ad335248b2dd` |
| Nov 19 companion PCAP | `232f54d597e60161bc9ca5113f803be8f649ea6d329144f92366b454f55bd2aa` |
| Nov 18 surface snapshot | `8b7c7bd846b99abbe10481e293299498726b3842e69fae66e031daeccd75752b` |
| Nov 18 process list | `c895fb47e3f01b14d9531b9875720fed48a3460623f2569e5cf94987ceefcb87` |

### Compare the main CarPlay window with the marker seen on the cluster

The retained November 19 trials identify **two different producer windows**. Only the marker trial has an owner-confirmed cluster image. The two recordings were taken separately.

| Observation | CarPlay playback log | Cluster marker trial |
| --- | --- | --- |
| Producer window | ID `1280`, group `cpvideogrp16838`, destination 1280 × 480 | ID `268444457`, first post on display index 1, pipeline 2, stride 3,200 bytes |
| Active output | The playback log names a screen writer and reports successful play. Its output URL has no physical display ID. | Both the first-post and before-removal snapshots identify `OTHER2` at 800 × 480. Its only scene window was `win-15`. Mirroring was disabled, pipeline 2 had a source, and pipeline 3 had none. |
| Cluster evidence | The companion capture contains no decoded B009 selection. | The marker capture contains two selection-1 notifications at 460 × 237, scale 1. The producer reported 216 frames over 30.35 seconds. The owner confirmed the rectangle and cross on the cluster and the factory arrow on the windshield. The owner observation establishes visible delivery but supplies no pixel bounds. |

This identifies an observed head-unit output capable of sending a separately produced image to the cluster. The physical marker trial supplies no evidence that the main CarPlay window fed that output. Receiver-side full-width coverage and instrument priority still require their own proof.

Reproduce the comparison with `python3 tools/v4/compare_archived_video_outputs.py "$HISTORICAL_OUTPUTS"`. The checker verifies the source hashes and reads both complete output snapshots. The packet selection counts come separately from V3's capture inventory entry for `corrected-canvas-live-2026-11-19/native-test.pcap`, SHA-256 `4e4a7a8435b851fb33f660d1ee9b1b44932dfe57071ab2dac39853ba42e58a7c`.

### Comparison with the existing decoded-video bridge

The G30 reference gives its cluster 620 × 313 content within an 800 × 480 backing. The separate HMIEmu bridge accepts the selected receiver's requested dimensions. In the retained HMIEmu revision, the LIVI bridge's decoded-video input selects Android Auto cluster channel 19. The default video source draws maneuver graphics from guidance data. Neither source provides a live Apple CarPlay map in this implementation.

V4 exercised the reusable part after decoding. We gave the reference `VideoFeed.send_picture` the 26 recorded map images, held frames and transparent withdrawal image from boot-02 at the J29's selection 1, 460 × 237. We collected its ordinary output chunks in memory, checked each offset and frame number, then compared each complete frame with the input hash from the original J29 receiver boot. **All 65 frames matched byte for byte across 13,195 chunks.** This records equivalence at the emulator video-input boundary. It supplies no evidence of a negotiated CarPlay cluster stream, a live phone feed or a change in receiver composition.

Run `python3 tools/v4/check_decoded_video_bridge.py "$HMIEMU" "$BOOT_02" "$MOTION_INPUT"`. The reference checkout was `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`. The test verified the original video ledger hash before comparing frames. [G30 implementation review](PIP-G30-REFERENCE-2026-11-18.md)

## Reproduction

Set S18T_SWFL to the original package file, ARM_QEMU to the system ARM emulator executable and APPLE_MAPS_RECORDING to the original published video. Run these commands from the repository root. The scripts verify their source hashes.

```sh
python3 tools/v4/check_source_streams.py "$S18T_SWFL" --qemu "$ARM_QEMU"
python3 tools/v4/extract_map_clip.py "$APPLE_MAPS_RECORDING" /tmp/supra-v4-apple-map-input
```

The evidence archive contains the source and receiver frames, session results and native dispatch result. Each boot's captures directory includes its comparison report. The Apple Maps run used boot-02 and the Google Maps and Waze run used boot-03.

## Public source material

- [Apple Maps recording](https://github.com/luka-dev/mib2q-carplay-rgi/issues/40#issuecomment-6194890855)
- [Google Maps photograph](https://github.com/MacsInSpace/mib-cluster-map/issues/97)
- [Waze photograph](https://github.com/luka-dev/mib2q-carplay-rgi/issues/40#issuecomment-6186996990)

## NBT Evo CarPlay Advanced 1.6.3 on the J29

The December 2 release notes address a J29/A90 report of incorrect and flickering turn arrows on the cluster and HUD with Apple Maps and Google Maps. The maintainer says the report lacked a vehicle log. The changes cover arrow selection from exit angle, retaining a pending maneuver for up to eight seconds, preserving fields across partial updates, and waiting one second before redrawing a changed arrow or street for the same maneuver. These are test cases for factory guidance while a V4 map is visible. The release notes provide no evidence that the J29 negotiated alternate-screen video. The pacing measurements in the same release came from a MINI 6WB bench.

- [Upstream release notes, tag UpdateFileOnly7](https://github.com/bugfinderx/Carplay-advanced-installer/releases/tag/UpdateFileOnly7)
- [nbtevo-carplay-advanced-1.6.3.zip](https://github.com/bugfinderx/Carplay-advanced-installer/releases/download/UpdateFileOnly7/nbtevo-carplay-advanced-1.6.3.zip) (1,169,264 bytes). GitHub lists SHA-256 `b02cdd62064d7302cc08cdb044d8e71d4b5ca348944e0a16ab935a8d24a1191d`.
