# Public 2.1 selectable readings — offline development

Public **2.1** is the new development candidate, built with internal `SUPRA_V24` / `SUPRA_V24_SETTINGS` flags. It is not historical internal V2.1. Installed and published **2.0.1/internal2.3.1 remains unchanged**. This work does not create or authorize an installation kit.

## Implemented menu and display contract

Media/Radio → Performance HUD gains **Data fields**, followed by five position selectors. Position names follow the selected layout (for example, Wave's Left/Middle/Right, Converge's Upper left/Center, Orbit's Inside tach). Each selector has the same ten choices; the main page has seven controls, rather than fifty metric entries. Duplicates are permitted and share acquisition. Choosing a different numeric RPM field does not replace the RPM source of the tach/shift logic.

| Choice | Source and evidence | Display / current qualification |
| --- | --- | --- |
| RPM | Existing factory EngineSpeed2 | RPM; installed path retained |
| Boost | Existing complete DME4205/4201 pair | PSI; installed freshness/recovery retained |
| Horsepower / torque | Existing factory sport feed | HP / lb-ft; factory values, not wheel measurements |
| Gear | Existing verified DME5940 | N/R/1–6; installed mapping retained |
| Oil temperature | Service01 PID5C, original reply `415c8f` | 103°C →217°F rounded; one parked read, no road qualification |
| Coolant temperature | Service01 PID05, original reply `410588` | 96°C →205°F rounded; one parked read |
| System voltage | Service01 PID42, original reply `414239f8` | 14.840V →14.8V; module voltage, not an independent battery measurement |
| Road speed | Service01 PID0D, original reply `410d00` | MPH; original point was stationary0, moving accuracy unverified |
| Atmospheric pressure | Service01 PID33, original reply `413363` | 99kPa; one parked read |

Original evidence is `car-baseline-2026-11-30-103955/dme-supported-telemetry.json`, retained privately. Its input SHA and replay result accompany this turn. These are service01 replies; the implementation does **not** assume the standard PID is available as a UDS F4xx DID.

All three230×36 layouts accept all five field assignments. Values shrink horizontally to fit narrow positions, labels follow the selected reading, and Orbit's lower labels now fit entirely inside the36-pixel height. Original six colors remain; Red, Orange, Yellow, Pink, Magenta, Teal and Ice Blue bring the total to13. The shift indication remains amber. Geometry and selection are source-rendered, not AI artwork.

`display-profile-v21` is a new versioned, bounded preference file. Existing style, shift enable/mode/threshold and legacy tach-color bytes remain separate. On first use the candidate inherits the legacy color and default five fields. Atomic writes reject invalid files, symlinks and occupied temporary names. Unsupported/corrupt input retains accepted state. Older2.0.1 ignores the new file, so rollback retains its original settings; colors selected only in2.1 intentionally do not rewrite the older six-color preference.

## Acquisition and diagnostic qualification

The existing asynchronous diagnostic owner now performs selected-only standard reads after publishing pressure and gear. No additional production socket owner is introduced. At most one optional transaction consumes remaining cycle time: it is skipped after50ms of existing work and has its own50ms deadline. The usual100ms cycle remains; slow optional replies do not block the RPM/rendering thread. Support pages00/20/40 must be valid and sequential, with continuation bits. Unsupported values stay unavailable. Duplicate fields do not multiply polling.

Slow readings target500ms and expire after2000ms. Speed targets200ms with priority after250ms and expires after500ms. These are scheduling/freshness policies, **not measured car refresh guarantees**. At constrained diagnostic capacity readings may become unavailable; they never receive invented fresh timestamps. Failures reset the shared connection, retain bounded reply/error evidence and back off the failing optional reading for one second (or the required support stage). Existing pressure/gear recovery remains in use.

The retained support pages advertise all proposed additional candidates:

| Candidate | Exact initial test | Still required |
| --- | --- | --- |
| Intake-air temperature | Service01 PID0F; exact positive length3 | Original replies and temperature plausibility |
| Throttle position | Service01 PID11; byte ×100/255 | Original replies; distinguish throttle from pedal |
| Accelerator pedal | Service01 PID49 and4A separately | Correlate D/E with owner pedal position; do not silently choose either |
| Calculated engine load | Service01 PID04; byte ×100/255 | Original replies; idle plausibility, later operating-range qualification |

These candidates are **not selectable yet**. An advertised support bit is not a measured value or validated interpretation.

`tools/v21_metric_diagnostics.py` provides an offline plan, retained-data replay and a socket transaction core exercised only with a local test peer. It does not expose a live collection command or open a vehicle connection. Its next-session contract is: logs first; fresh identity/health; existing diagnostic owner yielded; fresh support pages; up to10 reads per advertised candidate, at most30seconds total and100ms per transaction; original ordered TX/RX records, explicit failures and clock anchors. Unsupported candidates are skipped. No sessions, writes, resets or scanning are included. Integrating that core into the separately authorized, verified car-session controller remains required before collection; this is not a ready unattended car runner.

## Timing scope

`SUPRA_V21_METRIC_TIMING=1` records a frozen source snapshot for each rendering attempt, with its frame ID, selected metrics, timestamp origin and validity. Later selection ACKs correlate to that exact snapshot; unchanged/not-uploaded attempts and initial setup ACKs are reported separately. Factory timestamps are local receipts. Pressure uses the oldest request start in the accepted pair; gear and standard readings use request start. Source-to-ACK therefore includes retained source age and is not interchangeable across origins.

`tools/analyze_metric_timing.py` rejects missing/duplicate correlations and reversed clocks. It explicitly reports partial trailing input and unfinished frames. These records do not measure ECU acquisition, physical windshield scanout or true engine-to-photon latency. The next timing session must retain those boundaries; a display video requires a separate synchronized visible reference.

## Validation and remaining release gates

- Host renderer:150 slot/layout choices,13 colors, captured standard conversions, stale/invalid data, hidden frames, threshold/amber independence.
- Production menu callbacks with disclosed host framework stubs: all50 choices,13 colors, focus/finalize refusal, atomic-save failure, process recreation and persisted-menu-to-renderer changes.
- Real host worker with loopback protocol/DSI fixtures: defaults, all additional fields, repeated one field, unsupported pages, silent replies, wrong replies and one failed speed input alongside healthy other readings. Checks single ownership, selected-only queries, healthy freshness, continuing RPM and exact resource cleanup. Simulated data is labeled; these are not captured vehicle responses or receiver screenshots.
- Offline diagnostic tests: fragmented/coalesced records, wrong address/PID/length, truncated/oversized input, continuation gating and candidate formulas. Four timing-correlation tests and deterministic menu XML/reference checks.
- Legacy V2.3 layout/freshness/preference regression retained. New flags do not rebuild or replace installed artifacts.
- Separate QNX6.5 ARMv7LE GCC4.4.2 worker and native menu build; static dependency/import and menu-vtable checks. Compilation is not QNX worker execution.

Native HMI test results and exact final artifact hashes are recorded in the accompanying evidence summary. A complete new native-menu → paired-receiver integration run, QNX worker runtime checks, fresh extra-metric observations and exact permanent upgrade/rollback packaging are separate remaining release gates. No car connection, installation, startup edit, firmware write or V4 change occurred.

## Native menu result and artifacts

The exact final menu loaded in the retained QNX HMI. Native controller input selected all ten choices in the first position, including scrolling to atmospheric pressure; Ice Blue also saved. Back/reopen preserved both choices. The first final assertion incorrectly expected the main-page scene snapshot to contain a separate page's labels. The failed assertion/source was retained; entering Data fields through native input verified the saved value. No callbacks were forced and no preferences were seeded. This is page reopen, not a new process or physical reboot test. Host process-recreation persistence is separate.

The native menu shares the previously disclosed graphics/input/platform accommodations, including visible factory background artifacts. No new emulator platform changes were needed.

![Native Data fields menu](images/public21/data-fields.png)
![Native metric selection](images/public21/metric-choice.png)
![Native expanded color list](images/public21/colors.png)

Renderer output below uses explicitly simulated/retained example values; it is not a receiver screenshot.

![Three layouts with known readings](images/public21/simulated-known-readings.png)

The [sanitized evidence summary](evidence/public21-metrics-20261208.json) pins artifacts and scope. Seven four-second host worker cases completed with exact resource cleanup; maximum consumed RPM receipt gaps were17–23ms in those finite simulated cases. This does not qualify physical latency. Failure of one speed input left the other four optional readings available. The new diagnostic candidates remain absent from the normal menu.
## Verified private recovery

Engineering commit `2b5f57aa1297c15a158793bcd414f8c29148f538` is pushed on `v2-ux`. Its source snapshot, incremental bundle, original telemetry reply, tests (including failed attempts), target artifacts and native menu evidence are retained in a private owner-only Drive archive. A complete downloaded readback matched the archive SHA-256 and all 785 manifest members. See the [sanitized recovery record](evidence/public21-recovery-20261208.json).

The archive excludes disposable copies of the original emulator filesystem and its 2 GiB shared-memory workspace; their input/package/run identities remain in the evidence, and the original inputs remain in the existing private recovery collection. Installed 2.0.1, its release tag and the separate V4 branch are unchanged. Preexisting unpublished menu research remains untouched.
