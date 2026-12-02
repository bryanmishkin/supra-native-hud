# V2 sport candidate: next bounded car test

This test uses the230×36 performance bitmap, one steady/flashing shift light, native RPM and factory sport power/torque readouts. It does not change the receiver firmware or replace installed V1. Boost is unavailable. Factory hp convention and on-car property availability remain to be validated; no calibrated engine-power claim is made.

Private kit: `outputs/v2-sport-car-kit-2026-12-01`.
QNX worker SHA256: `7829e3011c3c6aaa078241d56335e72e1a3f123c61e415efac173c63d1b2cc78`.
Preserved V1 kit manifest: `ac903624ebda36039885a2d2fb36cc3f5d9403f22b554d448ab8ae584268c6c7`.

Use the existing [V2 session procedure](V2-CAR-TEST.md) for preflight, cooperative V1 pause, RAM upload, factory-hook checks, evidence collection and V1 return. Do not run both workers simultaneously. The new selection is `draw --sport --seconds 30 --shift-mode steady` (or `flash`) with that procedure's kit/output/verified-SSH arguments and current guidance/display confirmations. Without `--execute`, the runner only reports its plan and performs no network I/O. Sport mode rejects periods over30 seconds and combinations with pressure-probe/boost phases.

At the next connected, parked test:

1. Run preflight and preserve the installed-file verification. Pause V1 using the existing cooperative procedure; confirm normal displays before drawing.
2. Run the bounded sport candidate. It requests only native Vehicle GETs: RPM CD0 and percentage C7B at100 ms, unit C1F and scale C7A each second. Inspect the new `factory_sport` journal entries, source freshness and actual visual field placement. HP and torque are displayed only for matching factory hp/ft-lb units; other settings produce dashes. No conversion is silently guessed.
3. At normal engine idle, establish availability, units, refresh behavior and visibility; do not treat idle values as validation under load. The shift threshold is6500 RPM, so flash operation is established offline rather than by revving the stationary car to trigger it.
4. Verify complete withdrawal and empty owned resources at timeout. The existing `yield --sport` test exercises cooperative factory takeover in a separate bounded run. Any uncertain cleanup uses the existing recovery procedure; do not restart a second worker over uncertain state.
5. Collect logs, perform the usual normal owner iDrive restart, and run `verify-v1` after V1 is visibly updating. The verifier requires advancing RPM samples and unchanged installed-file hashes, not only a heartbeat.

The kit is prepared, not deployed. Native DSI acquisition and QNX execution still need this car test. The host emulator uses explicit synthetic input and passive-monitor fixtures; it proves sender/rendering/receiver/cleanup behavior within that scope.
