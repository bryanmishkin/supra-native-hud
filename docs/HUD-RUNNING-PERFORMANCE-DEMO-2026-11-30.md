> **Scope correction:** The demonstrated performance text occupies the factory menu popup. It does **not** satisfy the requested full windshield area shown by the 408×132 grid. The popup runner is retained research, not the next car test for that goal. Full-area custom rendering and complete visual cleanup remain required, with V1 and receiver firmware unchanged.

# Running performance HUD in the paired 008 emulator

The normal external list interface now displays a changing three-row performance HUD on the emulator's windshield output. The exact receiver application is unchanged. This is a functional text-based prototype, not arbitrary bitmap selection or a persistent driving release.

## Demonstrated behavior

- Forty simulated samples drive two acceleration/shift cycles from 1000 to 6800 RPM over approximately two minutes.
- The unchanged production `src/hud_core.cpp` calculates tach segments, shift lights and gauge PSI. The new host adapter `tools/hud_perf_text_demo_core.cpp` supplies explicitly simulated inputs; its validation flags do not validate real telemetry.
- The native text rows show TACH or SHIFT ticks, RPM SIM with changing RPM, and BOOST with changing simulated PSI. Missing simulated pressure displays `-- PSI`.
- Native receiver state remained FrameVisible / KILHud_On / KILHud_Show during the sustained run. This establishes normal external selection and live content updates in the full emulator, not a host-painted preview.
- All 450 correlated requests were acknowledged. The original table and both selection models were restored, six temporary resources removed, and their absence checked.
- The capture contains all 120 one-second samples in chronological order. The GIF preserves that cadence and includes imperfect frames; screenshots are not painted over or composited with invented content.

## Limits shown by the recording

Some output frames have missing rectangular sections or stale fragments. After withdrawal the emulator retains faded fragments despite native hidden/off state and resource absence. Neither visual cleanup nor uninterrupted picture integrity is proved. Native active-state evidence means menu timeout is not an established explanation for the partial frames. The separate GPU2D trace is empty; missing 2D support remains only a hypothesis, not a diagnosed cause.

This is the factory list's text presentation, with its frame and selection mark. It is not the custom curved bitmap layout, unrestricted 408×132 access, or calibrated live boost. The emulator's synthetic setup enables factory HUD-menu availability; the car test must observe its actual current availability rather than change receiver coding.

## Reproduction and evidence

From the repository root:

```sh
mkdir -p build
c++ -std=c++11 -O2 tools/hud_perf_text_demo_core.cpp src/hud_core.cpp -o build/hud-perf-text-demo-core
python3 -m unittest discover -s tests -p 'test_hud_perf_text_demo_core.py'
python3 -m unittest discover -s tests -p 'test_b00e*.py'
```

The private paired-emulator bundle contains `external_performance_demo.py`, `run_profile_inspect.py`, factory inputs, and all captured request/reply bodies. The launcher has a 240-second watchdog. Start that launcher, wait for the native SOME/IP server-ready marker, then run the performance demo once against that launcher's loopback port. It creates an instance only in the isolated emulator. Preserve or rename its existing output directory before another run. The driver needs the archived fixture paths and the local reference-emulator checkout supplied in the preceding complete checkpoint. Do not aim this private harness at a vehicle.

Evidence directory `performance-demo/` contains `samples.json`, `result.json`, `verification.json`, `frames/`, native HUD/cluster snapshots and `performance-hud-full-run.gif`. `runs/sixteenth-dynamic-performance/` contains the corresponding boot and native-state logs. SHA-256 for every captured frame is recorded. Private firmware and rendered factory artwork stay in Drive, not GitHub.

Host adapter validation covers shift progression, simulated pressure conversion, missing pressure, invalid RPM withdrawal, recovery and overlay withdrawal. These core checks are separate from visual emulator evidence. The 42 external text/snapshot tests also pass.

## Car verification

Use [the bounded native-text car test](HUD-NATIVE-TEXT-CAR-TEST-2026-11-30.md), with its fresh identity, V1 pause, current-model snapshots and free-resource checks. That test remains two short synthetic-RPM phases with boost unavailable; the two-minute simulation is not automatically authorized for the car. Verify all three rows on the windshield, changing RPM, complete disappearance, factory displays and V1 recovery before considering further integration. No repeat strip, Hz or factory grid test is needed.

Installed V1, its default renderer, receiver application and reference emulator source are unchanged. Only the separate host demonstration adapter and its test are added to this repository.
