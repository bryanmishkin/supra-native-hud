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
- The factory scene draws an opaque black rectangle near the center and a black backing behind the refuel warning. The test leaves the factory draw order intact. It covers an already-visible warning at one instrument state. Warning onset, changing RPM and speed, and other alerts require separate evidence.
- An earlier in-car marker reportedly filled the cluster. Its visible bounds and foreground order were unmeasured, so it is a lead for finding a stock route. [November 19 observation](GAUGE-CLUSTER-WALLPAPER-FINDING.md)

The tool checks the original GPU trace hash, then replays a fixed command range for each source image. Supply the directory containing vivrender.py, the original boot-02 directory, the extracted apple-maps frame directory, and an output directory.

```sh
python3 tools/v4/replay_cluster_background.py "$VIVRENDER_DIR" "$BOOT_02" "$APPLE_MAP_FRAMES" "$OUTPUT_DIR"
```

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
