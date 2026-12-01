# V2 native HUD popup

The owner paused the full408×132 investigation and requested V2 in the biggest space already demonstrated. This candidate uses the **272×132 factory HUD popup**. It is an externally rendered, three-row performance display with factory fonts and frame styling. It does not implement the curved bitmap tachometer or a persistent replacement for installed V1.

## Current candidate

- `PERF V2` title becomes `SHIFT` at the existing6500RPM display threshold.
- Comma-grouped RPM updates through an owned composite-text resource.
- Invalid RPM or sample age above500ms clears both the RPM value and shift cue. Zero RPM remains a valid value.
- BOOST remains `-- PSI`; no live boost source is presumed.
- Emulator frames are explicitly marked `/ SIM`. The demonstration includes800,2500,4250,6200,6500,7000RPM, a stale sample and zero.

The native popup provides three visible text lines. Its geometry and styling belong to the receiver, so the larger original gauge artwork is not presented as supported. The three-line layout is the largest custom-content surface verified so far, distinct from the wider but shorter road-label bitmap strip.

## Verification

The paired exact008 emulator received59 ordinary external SOME/IP transactions. All eight held states rendered on its windshield output, with different RPM values, the shift cue and stale-value clearing visually inspected. The normal sequence withdrew focus, restored the initial popup/selection state, removed its three resources and verified them absent. Both entire displays returned to baseline with **zero differing pixels**. All seven pinned runtime images retained their hashes. Boot and client exited successfully.

A second fresh boot sends SIGTERM after the4250RPM frame. The client completes43transactions including withdrawal/restoration/removal, and both full displays again return with zero differing pixels. Cleanup errors are empty, resources are absent, and all seven image hashes match. The interrupted client exits nonzero as expected; the supervising test records cancellation and succeeds.

The frame-policy tests cover missing/non-finite/out-of-range/stale samples, zero RPM, the shift threshold and simulation labeling. They do not establish a live telemetry feed.

## Reproduce offline

From the existing private workspace, run one emulator at a time:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-popup/run.py --workspace . --output /absolute/path/to/new-v2-result
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/v2-popup/analyze.py --output /absolute/path/to/new-v2-result
```

Add `--cancel-after-frame 2` to exercise SIGTERM cancellation after the4250RPM screenshot. The client handles cancellation through the same withdrawal/restoration/removal path. Every output directory must be new. The runner connects only to the freshly booted local emulator; it is not a vehicle installer or car transport tool.

## Vehicle status

Installed V1, receiver firmware and existing persistent defaults are unchanged. This candidate is **an emulator-verified preview**, not an installed live-RPM V2 release. The larger popup reuses factory menu ownership and has not yet received production factory-priority supervision. Its retained capture templates are valid for this controlled emulator checkpoint, not substitutes for a current vehicle-session restoration snapshot.

The next vehicle step is a bounded parked verification using current receiver identity, HUD menu setting, clean V1 pause and fresh factory popup/selection restoration state. Observe all three rows, RPM changes and complete disappearance, then verify normal V1 restoration. No firmware/coding change or persistent installation is needed for that verification. Live telemetry and driving operation remain separate integration work.
