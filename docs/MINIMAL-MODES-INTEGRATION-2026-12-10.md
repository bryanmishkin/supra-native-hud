# Minimal modes integrated with the stabilized HUD — 10 December 2026

The four optional minimal modes are connected to the native Media/Radio menu and the stabilized HUD worker. The combined native-menu / stock receiver emulator completed21 stages and2083 complete230×36 frame correlations. Settings survived native HMI application recreation and a separate host supervisor restart. The physical car and installed public2.1.1 remain unchanged. This is a new private candidate, not a published release or a vehicle endurance result.

The subsequent [My Vehicle relocation](MY-VEHICLE-MENU-2026-12-10.md) supersedes this report’s package selection and Media/Radio entry. It reuses the unchanged worker/menu-library and combined runtime evidence below.

## Behavior

Dashboard style retains Wave, Converge and Orbit, adds the previously held Ramp, and adds Shift cue, Shift cue + Ramp, Speed only (MPH), and Speed alert (MPH). The sparse modes are optional. The accepted smoothed Ramp geometry is reused; the separate square remains above it with black separation. The full dashboard's saved metric fields are not rewritten by a mode change.

Minimal view settings offers rendered brightness25–100% in5% steps,13 cue/speed/alert colors,20–150MPH alert threshold,1Hz or0.5Hz pulse cadence and1–3 pulses. The existing native sliders and checkbox patterns are reused. Existing shift enable, RPM threshold and steady/flash controls govern both square modes. Speed alert is opt-in by selecting that view, rearms3MPH below the threshold, and alternates digit color without blanking digits. Stale/invalid speed suppresses its optional readout and cancels pending alerts; stale RPM/shift suppression and factory ownership remain intact. No claim is made for more factory warnings than previously qualified.

The new canonical `minimal-display` file holds seven settings. Reads validate owner, regular-file identity, bounds and canonical bytes; saves use an exclusive0600 temporary file, fsync and atomic rename. The worker reuses its existing100ms preference refresh. Defaults are not written by installation. A failed save is shown in the menu. The four sparse styles use the existing acquisition scheduler: square/Ramp modes request no hidden extra metrics, and speed views select only the existing factory speed input. No additional diagnostic client is created. The RPM/factory sport feed still runs under the existing worker lifecycle in all modes.

## What ran

- Production native callback source: eight layout choices, seven new settings, every allowed choice, invalid slider limits, wrong-focus rejection, failed atomic save, plugin destruction/recreation, worker preference reading and unchanged full-layout fields. Address/undefined-behavior checks passed.
- Renderer checks: unchanged full-layout delegation, standalone cue geometry, smoothed Ramp/digits, original-source freshness, opt-in speed alert, hysteresis and bounded pulse policy. Address/undefined-behavior checks passed. Earlier design controls remain in `MINIMAL-HUD-MODES-2026-12-10.md`.
- Native QNX HMI/PluginApp execution with the existing graphics/input accommodations; ordinary knob events selected modes and settings. A separately instrumented menu observes actual saved bytes. Its eight-file bridge commits only complete native rounds; it never writes expected preferences into the menu. Three incomplete rounds were rejected. The bridge and modeled factory telemetry/lease are explicit test boundaries.
- The actual host supervisor and worker sent uploads through a byte-preserving loopback relay into the unchanged paired008 receiver emulator.2083 complete received/rendered frame matches were found, across586 uploads and3550 transactions. No modified receiver application, debugger frame copy or larger-surface claim is involved.
- All seven new preference values plus style6 survived native HMI process restart and separate supervisor restart. Returning to Wave restored the original full layout/profile. Dashboard Off before restart, after restart and at final withdrawal restored both entire receiver displays pixel-for-pixel; no owned resources remained.

Native HMI screenshots retain the existing emulator’s lower-edge graphics artifacts. These are real emulator captures, not physical head-unit appearance validation; the independent stock-receiver pixel comparisons are unaffected.

The restart harness initially sent Menu before the second HMI controller was ready. One ordinary Menu key after readiness resumed the same run; the corrected harness waits for that second readiness marker. This was a test synchronization correction, not a production menu change or forced callback. Preserve `restart-input-correction.json` with raw evidence.

## Stabilization and upgrade

The candidate reuses the exact qualified RPM-recovery supervisor (`0bbd0f4f…`) and builds the worker on that same stabilization source: original callback timing/freshness, factory route recovery, bounded critical journals, explicit stale-RPM exit snapshots and bounded restart cooldowns. It retains the installed repaired handoff library (`e8190abe…`). Original upstream missing RPM replies remain a vehicle evidence gap; these recovery changes do not invent a cause.

The package baseline is installed public2.1.1/internal2.4.1 plus `handoff-20261209`. New internal2.4.4-minimal/public2.2.0-candidate replaces the matched supervisor/worker and five-file menu; installed enable, settings, firmware and startup configuration are preserved. The previous standalone stabilization and held Ramp archives stay historical/private.

Rollback restores the exact installed pair and original menu. If a new unsupported style4–8 was selected, it restores only the captured compatible style or its original absence; other later settings, including minimal-display, survive. Exact menu restoration and read-only storage are required before HUD rollback. Permanent enable is never consumed by a normal upgrade. Unknown baselines, mixed repair components and incomplete state are refused.

See `NEXT-MINIMAL-UPGRADE.md` and the selected identities in `NEXT-DEPLOYMENT.json` for the short next authorized session. Logs first, exact installed/runtime/loader checks, guarded combined swap, normal permanent activation, one owner restart and brief menu/HUD acceptance. No extended stability wait or repeated full install is requested. Target worker/supervisor execution, physical knob acceptance, physical restart persistence and road reliability remain to be confirmed in that session. Native menu execution and static QNX import checks do not replace those checks.

## Final qualification and artifacts

The exact uninstrumented five-file production menu separately passed native HMI knob selection of all four modes, both brightness/speed sliders, back/reopen and retained values. It contains no observer or added rehearsal focus event. The observer build remains a distinct private artifact.

Seven existing RPM-recovery cases plus three minimal-Ramp recovery cases passed with real host processes: lost replies, blocked sends, stale-frame selection, factory arrival during retry, STOP, repeated-loss backoff and uncertain-cleanup quarantine.462 upgrade regressions and23 focused menu/bridge/transaction tests passed; renderer and native-callback address/undefined-behavior checks passed.

The final private package passed **82 actual-file interrupted upgrade/rollback cases**, using retained owner preference bytes. Fourteen unrelated original paths (including permanent enable and the repaired handoff hook) were checked at every mutation. Exact menu and HUD rollback, owner settings/absences, later minimal settings, refusal of either old handoff component and standalone packaged CLI plans all passed. Host process health/mount state remain disclosed modeled transaction boundaries, not QNX power-loss qualification.

Worker SHA-256: `ee4a73f59c00929302328cbf8c32a6835b78d23ebcdc69e86fd05b73e01b1d1a`.
Supervisor SHA-256: `0bbd0f4fbb6ec73f21abbdea448586189ebc5fc31ac383d57c3073fc81c82866` (reused exact stabilized binary).
Private archive SHA-256: `5ff550732bc9b084581d0fbe6107412946ae8a96d3ecf6bb4d572a8fe2e513c9`.

[Machine-readable sanitized evidence](evidence/minimal-modes-integration-20261210.json) · [Unedited emulator screenshots](design/minimal-native/README.md).

Private originals are under `outputs/minimal-integration-20261210`, `outputs/minimal-native-combined-20261210` and `outputs/minimal-production-menu-20261210`. Failed build/test controls and the restart-input correction remain retained. Firmware/SDK/vehicle originals remain outside Git; input identities are pinned in the private run manifests. All experiment-owned emulator/worker processes are stopped.

Private Drive readback verified all8572 archived members and the full archive SHA-256. [Recovery checkpoint](evidence/minimal-modes-recovery-20261210.json). The engineering commit is `9fd0f5baf146eefb622fffc8d7100117b5d73065`; source is pushed on `v2-ux` and the isolated integration branch.
