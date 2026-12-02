# V2 sport candidate: next bounded car test

This test uses the230×36 performance bitmap, one steady/flashing shift light, native RPM and factory sport power/torque readouts. It does not change the receiver firmware or replace installed V1. Boost and live gear are unavailable; the gear position displays a dash. Factory hp convention and on-car property availability remain to be validated; no calibrated engine-power claim is made.

Private kit: `outputs/v2-refinement-car-kit-2026-12-01`.
QNX worker SHA256: `b1c6cf9188f6995a3d6a7408c08ab97c65238f178ab9a27e17159db3844bdcd6`.
Preserved V1 kit manifest: `ac903624ebda36039885a2d2fb36cc3f5d9403f22b554d448ab8ae584268c6c7`.

Use the existing [V2 session procedure](V2-CAR-TEST.md) for preflight, cooperative V1 pause, RAM upload, factory-hook checks, evidence collection and V1 return. Do not run both workers simultaneously. The new selection is `draw --sport --seconds 30 --shift-mode steady` (or `flash`) with that procedure's kit/output/verified-SSH arguments and current guidance/display confirmations. Without `--execute`, the runner only reports its plan and performs no network I/O. Sport mode rejects periods over30 seconds and combinations with pressure-probe/boost phases.

At the next connected, parked test:

1. Run preflight and preserve the installed-file verification. Pause V1 using the existing cooperative procedure; confirm normal displays before drawing.
2. Run the bounded sport candidate. It requests only native Vehicle GETs: RPM CD0 and percentage C7B at100 ms, unit C1F and scale C7A each second. Inspect the new `factory_sport` journal entries, source freshness and actual visual field placement. HP and torque are displayed only for matching factory hp/ft-lb units; other settings produce dashes. No conversion is silently guessed.
3. At normal engine idle, establish availability, units, refresh behavior and visibility; do not treat idle values as validation under load. The shift threshold is6500 RPM, so flash operation is established offline rather than by revving the stationary car to trigger it.
4. Verify complete withdrawal and empty owned resources at timeout. The existing `yield --sport` test exercises cooperative factory takeover in a separate bounded run. Any uncertain cleanup uses the existing recovery procedure; do not restart a second worker over uncertain state.
5. Collect logs, perform the usual normal owner iDrive restart, and run `verify-v1` after V1 is visibly updating. The verifier requires advancing RPM samples and unchanged installed-file hashes, not only a heartbeat.

The kit is prepared, not deployed. Native DSI acquisition and QNX execution still need this car test. The host emulator uses explicit synthetic input and passive-monitor fixtures; it proves sender/rendering/receiver/cleanup behavior within that scope.

## Read-only post-test report

Use `tools/summarize_v2_sport_trial.py --journal JOURNAL --worker-result RESULT --provenance vehicle-unverified --output NEW_REPORT.json` on the collected active journal and terminal worker stdout. For emulator fixtures use `--provenance synthetic`. The tool never contacts the vehicle and refuses to overwrite an existing report. It binds both inputs by SHA256 and reports independently: available/unavailable power/torque records and transitions, observed ranges, RPM source gaps, request acknowledgments and worker-reported cleanup. It does not certify calibration, optical refresh, visual car cleanup or V1 return. Existing records do not distinguish expiry from every other reason for unavailable values.

The saved expiry run yields50 performance records:6 available then44 unavailable, one loss per field;49 RPM samples with100 ms median/200 ms maximum gaps;317 requests and317 ACKs. Five tests cover missing evidence, invalid values, timestamp reversal, availability loss and cleanup/ACK separation.

The current candidate suppresses identical wide-V2 uploads between500 ms refreshes while retaining100 ms input checks. Changed values, expiry and flash phases bypass that limit. During the parked test, verify the display remains stable while values hold and updates promptly when valid readings change. Installed V1 retains its original behavior.
