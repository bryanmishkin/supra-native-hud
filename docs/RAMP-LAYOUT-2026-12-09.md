# Ramp layout — next revision candidate

Ramp adds the owner's approved rising-bar design to the existing 230 × 36 row. It is selected under **Media/Radio → Performance HUD → Dashboard style → Ramp**. The current public/installed 2.1.0 remains unchanged; this work is committed on `v2-ux` for the next revision.

![Approved renderer output, enlarged six times](design/ramp/approved-layout.png)

The large gear uses original rounded, bold italic vector outlines for N/R/1–6. The centered orange-red shift light has a five-pixel top margin. Twenty-four slanted segments rise to the existing full-scale RPM endpoint. Moving the shift threshold does not rescale the tach. Base and warning colors, shift enable, threshold and flash/steady settings retain their existing behavior.

Ramp displays a dedicated gear regardless of the five saved metric selections. It polls only the visible gear through the existing factory diagnostic owner; hidden boost and extra readings are not polled. The saved field profile is preserved for switching back to Wave, Converge or Orbit. Stale or invalid gear displays a dash rather than a retained number.

## Offline evidence

| Check | Result and scope |
| --- | --- |
| Real receiver rendering | Unmodified paired Supra 008 receiver: six-second steady and flash runs, 19/34 submitted frames, 468 matching complete 230 × 36 observations per run, 6/8 distinct matched frames. Repeated observations are not unique uploads. |
| Shutdown | Both complete displays exactly restored after each run; worker cleanup verified and owned emulator processes stopped. |
| Native menu | Exact candidate menu loaded in the existing native HMI emulator. Normal controller input selected Ramp, left the page and reopened it with Ramp retained. This is not a physical head-unit reboot. |
| Persistence | Host production-plugin recreation and preference-reader tests retain style 4; native Back/reopen tested separately. Bridge accepts 4 and refuses unknown style 5. |
| Gear and shift controls | All N/R/1–6 glyphs, invalid/stale/future data, all saved metric choices, 61 thresholds, full-scale/overrun, steady/flash/off, 13 base colors and 39 warning choices passed. ASan/UBSan passed. |
| Existing layouts | 36 complete Wave/Converge/Orbit frames remain byte-identical to immutable `v2.1.0`; legacy V23-only tests pass. |
| Real host worker, modeled telemetry | Ramp receives gear 3 with no hidden pressure/extra polls; default and extra-field controls also pass with zero HSFZ peer connections. These are fixture results, not additional vehicle observations. |
| Build | Isolated retained QNX SDK produced worker and menu binaries; static ABI/import gates passed. No vehicle execution of this candidate. |
| Render cost | Mac host: 2,173 µs first render and 7.785 µs cached mean over 10,000 renders. Coverage is computed once. This is not QNX performance or physical display latency. |

![Native menu selection](design/ramp/ramp-selected.png)

![Actual native receiver output](design/ramp/receiver-full.png)

[Actual receiver sequence](design/ramp/receiver-sequence.gif) is slowed for inspection. [Image provenance](design/ramp/provenance.json) and [machine evidence](evidence/ramp-layout-20261209.json) identify the exact outputs. The HMI uses the retained graphics/input/platform accommodations; screenshots retain its lower-screen artifacts. Receiver telemetry is simulated RPM and modeled factory gear. No new all-warning or road-endurance claim is made.

## Implementation and reproducibility

`src/ramp_bitmap.inc` supplies cached vector coverage, rising bars and the lamp. The existing renderer supplies freshness, colors and shift state. `acquisitionProfile()` selects effective gear-only polling without changing saved preferences. Native menu action 113 and model 163 expose appended style 4, with the existing focus and atomic-write guards intact. The production package keeps the existing plugin identity.

`environment/build-ramp-candidate.sh` builds only the relevant candidate artifacts. Focused tests are `tests/test_ramp_layout.cpp`, the V21 settings/schema tests, `tests/test_v24_menu_bridge.py`, `tests/cablefree_metrics_worker.py` (Ramp/default/extra cases), and `tests/rpm_native_receiver.py --ramp`. `tools/ramp_menu_smoke.py` operates the existing prepared disposable native HMI environment and records exact package identities, controller events, screenshots and its own shutdown.

Private evidence retains the source identities, exact build commands and artifacts, original reference, frames, logs and failed controls. The initial unit fixture supplied a stale timestamp; a worker-test counter classified gear replies as pressure; the first HMI run timed out while the inspector initialized. Those failures are retained alongside the corrected focused tests, with no production validation bypass.

[Private recovery verification](evidence/ramp-recovery-20261209.json) records the owner-only Drive archive and successful downloaded verification of all 469 member hashes and sizes. Reused original emulator inputs and excluded transient memory/draw dumps are explicitly listed; original files remain retained locally.

Target worker SHA-256: `a263da70d22038c13fa303006c5b3ce6eb1963e76efffaac3269b6a9a4c24786`.

Target menu SHA-256: `20f4bb702ab993013b99b1c1afe8b1394ec5e0586cac67429c2e97528f002b3d`.

## Before a vehicle upgrade

This is an implemented, offline-tested layout candidate, not a newly published install package. The next combined worker/menu package must pin these new artifacts and its exact installed baseline, preserve permanent startup/settings, and retain matched menu/worker rollback. The current release understands styles 1–3: rollback must restore the saved baseline style rather than leave a newly selected 4 for an older worker. Existing hash checks must remain strict. Physical menu/worker acceptance and normal restart remain separate qualification steps. No car connection, installed-file change, release retag or receiver modification occurred here.
