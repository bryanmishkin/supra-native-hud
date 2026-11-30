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

HMIEmu's setup patches boot behavior and supplies coding stand-ins. It was not executed. Those changes cannot substitute for unchanged receiver behavior, and its 006 addresses are not 008 evidence.

## Targeted verification

First establish whether this Supra's stock navigation ever shows an actual map/junction picture on the windshield. Arrows and distance alone do not establish video. No new trip is requested solely for this question.

If stock windshield video exists, capture its startup/transition with the existing bounded passive capture tooling, while parked and using normal factory controls. Record sink selection, dimensions, matching completion, metadata and both displays. Start capture before the transition; silence after an established route is inconclusive. Do not create a custom producer, send a guessed destination, change coding or repeat factory patterns. Restore normal navigation/HUD settings, stop navigation, verify normal displays, verify unchanged V1 files and visible updates, and collect the capture runner's cleanup receipt.

A genuine Supra HUD selection and matching frame contract are required before admitting a separate performance-image producer. That later test must present A then B, preserve factory priority, stop after a fixed interval, remove only its owned graph/resource/window, and verify V1 restoration. It is not ready yet; the new source and metadata replay do not bypass the missing selection evidence.

## Offline reproduction

Use the existing analysis environment with Unicorn, Pillow and NumPy and private decoded `5ffc-49800000.bin`, SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`:

```sh
python tools/verify_hud_video_metadata_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/video-metadata-native.json
python tools/verify_hud_perf_commit_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/native-commit.json
```

Both tools hash-check input and perform no network operations or firmware edits. Private generated tables, captures, firmware and archives stay outside GitHub. Installed V1 remains unchanged.
