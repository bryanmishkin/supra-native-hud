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
