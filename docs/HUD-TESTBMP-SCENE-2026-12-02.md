# TestBmp custom artwork: actual scene proof, 2 December 2026

## Result

PASS in the paired Supra 008 emulator with an isolated modified asset package. These are actual emulator display captures, not decoded-asset previews. Each 408 × 132 source bitmap matches all 53,856 RGB pixels at HUD framebuffer origin (36, 54). No scaling or clipping was observed.

| Stage | Result |
| --- | --- |
| Substitute custom pixels in isolated NAND package | Passed |
| Native asset lookup and TestBmp binding | Passed through normal scene execution |
| Render custom A on HUD | Exact 53,856-pixel match |
| Select custom B without STOP | Exact match; 2,702 pixels changed |
| Return to custom A without STOP | Exact match to first A frame |
| STOP cleanup | HUD and cluster both match baseline, zero changed pixels |
| Arbitrary external asset delivery | Not demonstrated |
| Continuous telemetry or same-asset runtime replacement | Not demonstrated |

A and B contain simulated RPM 4,250 and 6,200, respectively. PSI is unavailable and drawn as dashes. This is a rendering experiment, not a live performance HUD or an installable V3.

## Controlled change

The experiment copies the existing emulator family to a separate directory. It substitutes bitmap payloads for `Imports#hud#hud_TestBmp#0x5c_m15_grid_and_circles` and `Imports#hud#hud_TestBmp#0x5d_m15_measure_1_5x13` in the first NAND package. The native names, bitmap headers, package offsets and stored allocation lengths are retained. Compressed payloads fit existing allocations, with zero padding after the zlib stream.

Only the isolated `5ffe.bin` and its corresponding NAND image change. Logical NAND block 9 is rebuilt with page ECC and block CRC. Exact 008 Hamming/BCH routines at Thumb 0x3af120/0x3af0d6 match original OOB data; the CRC routine at 0x3b2400 passes the builder sanity check. The padded boot application prefix matches the captured 008 application SHA-256 recorded in prepare.py.

The original emulator files remain hash-identical. Executable images in the experiment remain hash-identical to originals. No executable patch, provider-pointer write, physical car connection, V1 change, V2 change or receiver flashing occurred. This does not demonstrate custom rendering with the car's unchanged asset storage.

## Execution and evidence

The normal paired emulator boots, receives ignition frames, settles for 80 seconds and clears TestBmp before baseline capture. Loopback diagnostic requests select the two factory names now containing custom pixels:

1. `3102a102` → `7102a102`: baseline STOP.
2. `3101a1025c000000` → `7101a102`: custom A.
3. `3101a1025d000000` → `7101a102`: custom B.
4. `3101a1025c000000` → `7101a102`: custom A again.
5. `3102a102` → `7102a102`: final STOP.

Frames are captured three seconds after selection; this establishes discrete selection, not a refresh-rate benchmark. Final cleanup is captured four seconds after STOP. Both displays are compared to their pre-test baselines.

Private evidence directory: `outputs/v3-testbmp-scene-c-2026-12-02`, containing `asset-substitution.json`, `scene-analysis.json`, expected-source images and the `scene/` actual captures, requests/replies and boot logs. Earlier attempts aborted during checksum/address validation before scene execution; they are not passing evidence.

## Reproduce

From the parent workspace, using its established emulator dependencies:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-scene/prepare.py --workspace . --output outputs/testbmp-scene-new
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-scene/run.py --workspace . --experiment outputs/testbmp-scene-new
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-scene/analyze.py --experiment outputs/testbmp-scene-new --original outputs/hud-full-emulator-008/supra-mid
```

Both preparation and execution refuse to overwrite their output directories. The runner allows only the listed selector/STOP requests over emulator loopback and attempts STOP on failures. Source and original-image hashes are checked after the run.

## Remaining boundary

The renderer can display our artwork across the full target area. The remaining deployment problem is supplying custom pixels to this binding while keeping physical receiver assets and firmware unchanged. Switching two preloaded assets does not answer that problem. The next independent experiment should test runtime replacement/cache invalidation in the isolated emulator, measuring whether the existing binding refreshes; any result must distinguish emulator-injected data from a demonstrated external producer interface. There is no basis here to flash the receiver or call V3 car-ready.
