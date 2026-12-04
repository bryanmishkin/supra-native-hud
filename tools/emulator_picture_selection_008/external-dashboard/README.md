# External performance-dashboard adapter

Disposable modified Supra008 emulator application only. See [measured result and limitations](../../../docs/HUD-EXTERNAL-DASHBOARD-2026-12-04.md). This is not a vehicle installer or stock receiver API.

Latest: [contention correction and exact warning return](../../../docs/HUD-DASHBOARD-CONTENTION-2026-12-04.md). Removal requests are atomically latched; STOP remains pending until encoded storage and graphics ownership are released. The normal callback retries while unselected. The warning observer freezes new uploads after the first native return and independently verifies its generation and complete pixels.

- `component.c`: original-owner construction, accepted-source copying, native decoding on the ordinary render tick, inactive-buffer replacement, stale/refuel withdrawal and cleanup. No embedded dashboard frames.
- `build_component.py`: exact-input checks, freestanding ARM build and complete private byte-patch manifest. The state tracks pending cleanup and its target; fresh inputs are not rate-limited by legacy build options.
- `dashboard.cpp` / `frames.py`: actual V2 artwork plus explicitly simulated performance values, composed408×132 outside the receiver. Gear remains unvalidated.
- `run.py` / `external_client.py`: fresh paired-emulator lifecycle, B00E sender, raw request/reply preservation, read-only QMP observations and complete-display checks.
- `warning_phase.py`: existing captured refuel stimulus and factory-control comparison. Requires the separately pinned emulator link-proxy config.
- `verify_adapter.py`: disclosed shared-routine fixture controls, separate from paired admission/display proof.
- `verify_contention.py`: deterministic ARM lock-contention schedules, with native RIC/control code and disclosed graphics/decoder/OS models. `--baseline` verifies the two original bugs against the previous build.
- `analyze.py`: independent wire→input→actual RGB screen comparison, original-owner/pixel checks and cleanup audit.
- `analyze_warning_return.py`: native first-return generation → exact B00E request → complete actual HUD crop.
- `make_sequence.py`: sampled native screenshots to presentation GIF, without substituting input artwork.

From the repository, with the existing private inputs and `work/analysis-venv`:

```sh
# Choose NEW private directories; prepare.py refuses an existing run directory.
mkdir ../../outputs/EXTERNAL-DASHBOARD-NEW
c++ -std=c++11 -O2 -Isrc src/hud_core.cpp src/tach_bitmap.cpp \
  tools/emulator_picture_selection_008/external-dashboard/dashboard.cpp \
  -o ../../outputs/EXTERNAL-DASHBOARD-NEW/dashboard
../../outputs/EXTERNAL-DASHBOARD-NEW/dashboard ../../outputs/EXTERNAL-DASHBOARD-NEW

../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/build_component.py \
  --image ../../outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin \
  --output ../../outputs/EXTERNAL-DASHBOARD-NEW/build --divider 1 --yield-hud-cc
../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/verify_adapter.py \
  --image ../../outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin \
  --build ../../outputs/EXTERNAL-DASHBOARD-NEW/build
../analysis-venv/bin/python tools/emulator_picture_selection_008/autonomous-native/prepare.py \
  --workspace ../.. --build ../../outputs/EXTERNAL-DASHBOARD-NEW/build \
  --experiment ../../outputs/EXTERNAL-DASHBOARD-NEW/run
AUTONATIVE_BUILD="$PWD/../../outputs/EXTERNAL-DASHBOARD-NEW/build" \
EXTERNAL_DASHBOARD_ART="$PWD/../../outputs/EXTERNAL-DASHBOARD-NEW" \
TESTBMP_SETTLE_SECONDS=95 \
../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/run.py \
  --workspace ../.. --experiment ../../outputs/EXTERNAL-DASHBOARD-NEW/run
../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/analyze.py \
  ../../outputs/EXTERNAL-DASHBOARD-NEW/run
../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/make_sequence.py \
  ../../outputs/EXTERNAL-DASHBOARD-NEW/run ../../outputs/EXTERNAL-DASHBOARD-NEW/presentation
```

Run paired emulators serially. The runner uses loopback endpoints and the existing paired emulator; it does not open a vehicle connection. Do not set historical GDB/patch environment switches. Original files are hash-checked before copying and again by the independent analyzer.

For the warning run, copy the previously pinned `warning-config-h.json` privately, change only `arm_file` to the new run's `scene/stimulus-armed.json`, and set `AUTONATIVE_LINK_PROXY_CONFIG` to that new config and `EXTERNAL_WARNING_CONTROL=1`. Preserve its source-image/capture-report/payload hashes. Analyze the resulting SPI streams with `autonomous-native/analyze_proxy.py`. This supplies the captured factory warning through the emulated peripheral; it is not external artwork delivery. Artwork continues through B00E.

Additional focused checks, using the new build and a NEW output directory:

```sh
../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/verify_contention.py \
  --image ../../outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin \
  --build ../../outputs/EXTERNAL-DASHBOARD-NEW/build \
  --output ../../outputs/EXTERNAL-DASHBOARD-NEW/contention
../analysis-venv/bin/python tools/emulator_picture_selection_008/external-dashboard/analyze_warning_return.py \
  ../../outputs/EXTERNAL-DASHBOARD-NEW/run
```

Current successful evidence: `outputs/v3-dashboard-contention-2026-12-04/`, buildB, `interleavings-release/report.json`, and `run-a/scene/acceptance.json`, `warning-return-acceptance.json`, `external-warning.json`, `independent-warning-proxy.json`. Forced lock schedules are CPU fixtures; the paired run has no forced locks, debugger writes or host-directed callback execution.

For a later review of saved evidence, both `analyze.py` and `analyze_warning_return.py` accept `--output /absolute/path/to/new-review.json`. The destination must not exist; this mode leaves the original acceptance files untouched. The imported `audit()` functions only read evidence. A reanalysis is not a new paired-emulator run.

Historical successful evidence under `outputs/v3-external-dashboard-2026-12-03/`: `run-g/scene/acceptance.json`, `run-h/scene/acceptance.json`, `run-h/scene/external-warning.json` and `run-h/scene/independent-warning-proxy.json`. BuildE is the executed component; `build-final` emits identical component bytes with corrected manifest descriptions. Failed runsA–F and their exact harness/build versions remain private. Firmware images, patch bytes, target binaries, screenshots and captures belong outside Git.
