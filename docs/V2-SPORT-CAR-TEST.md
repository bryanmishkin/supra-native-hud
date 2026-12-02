# V2 sport candidate: next bounded car test

This test uses the230×36 performance bitmap, one steady/flashing shift light, native RPM and factory sport power/torque readouts. It does not change the receiver firmware or replace installed V1. The combined mode adds the existing pressure reader asynchronously and Vehicle property0x228 for gear. Missing/stale data display dashes. Numeric gear mapping is a candidate pending comparison with this six-speed manual Supra. Factory hp convention and on-car property availability remain to be validated; no calibrated engine-power claim is made.

Private kit: `outputs/v2-settings-car-kit-2026-12-01`.
QNX worker SHA256: `66cd334f05ee1470963d8025fe8ac053032b872d8e130bee7bef7b0300c9416f`.
Preserved V1 kit manifest: `ac903624ebda36039885a2d2fb36cc3f5d9403f22b554d448ab8ae584268c6c7`.

Use the existing [V2 session procedure](V2-CAR-TEST.md) for preflight, cooperative V1 pause, RAM upload, factory-hook checks, evidence collection and V1 return. Do not run both workers simultaneously. The new selection is `draw --sport --seconds 30 --shift-mode steady` (or `flash`) with that procedure's kit/output/verified-SSH arguments and current guidance/display confirmations. Without `--execute`, the runner only reports its plan and performs no network I/O. Sport and combined modes reject periods over30 seconds. For combined pressure use `draw-boost --wide --sport --seconds 30`, retaining the existing40/40 pressure-probe, layout confirmation and explicit candidate-pressure confirmation gates. Run `probe-boost` separately without `--sport`.

At the next connected, parked test:

1. Run preflight and preserve the installed-file verification. Pause V1 using the existing cooperative procedure; confirm normal displays before drawing.
2. Run the bounded sport candidate. It requests only native Vehicle GETs: RPM CD0, percentage C7B and gearbox228 at100 ms, unit C1F and scale C7A each second. Inspect the new `factory_sport` journal entries, source freshness and actual visual field placement. HP and torque are displayed only for matching factory hp/ft-lb units; other settings produce dashes. No conversion is silently guessed.
3. Compare logged raw gearbox codes with the actual cluster where safely observable; do not infer forward gear from RPM/speed or assume an automatic-transmission enum is correct on this manual car. At normal engine idle, establish availability, units, refresh behavior and visibility; do not treat idle values as validation under load. The shift threshold is6500 RPM, so flash operation is established offline rather than by revving the stationary car to trigger it.
4. Verify complete withdrawal and empty owned resources at timeout. The existing `yield --sport` test exercises cooperative factory takeover in a separate bounded run. Any uncertain cleanup uses the existing recovery procedure; do not restart a second worker over uncertain state.
5. Collect logs, perform the usual normal owner iDrive restart, and run `verify-v1` after V1 is visibly updating. The verifier requires advancing RPM samples and unchanged installed-file hashes, not only a heartbeat.

The kit is prepared, not deployed. Native DSI acquisition and QNX execution still need this car test. The host emulator uses explicit synthetic input and passive-monitor fixtures; it proves sender/rendering/receiver/cleanup behavior within that scope.

## Read-only post-test report

Use `tools/summarize_v2_sport_trial.py --journal JOURNAL --worker-result RESULT --provenance vehicle-unverified --output NEW_REPORT.json` on the collected active journal and terminal worker stdout. For emulator fixtures use `--provenance synthetic`. The tool never contacts the vehicle and refuses to overwrite an existing report. It binds both inputs by SHA256 and reports independently: available/unavailable power/torque records and transitions, observed ranges, RPM source gaps, request acknowledgments and worker-reported cleanup. It does not certify calibration, optical refresh, visual car cleanup or V1 return. Existing records do not distinguish expiry from every other reason for unavailable values.

The saved expiry run yields50 performance records:6 available then44 unavailable, one loss per field;49 RPM samples with100 ms median/200 ms maximum gaps;317 requests and317 ACKs. Five tests cover missing evidence, invalid values, timestamp reversal, availability loss and cleanup/ACK separation.

The current candidate suppresses identical wide-V2 uploads between500 ms refreshes while retaining100 ms input checks. Changed values, expiry and flash phases bypass that limit. During the parked test, verify the display remains stable while values hold and updates promptly when valid readings change. Installed V1 retains its original behavior.

## Combined source and failure evidence — 1 December

The original HMI gearbox decoder at0x2465f7c executes unchanged in Unicorn: all256 byte values plus an empty reply pass. Its constructor binds Vehicle+0xACC to property0x228; the native decoder accepts one byte0..15. Native consumers establish1=N and3=P. Reference enum interpretation supplies2=R,4=D,5..12=gears1..8, but does not prove this manual car emits those numeric codes. The bounded candidate logs raw values and maps them explicitly; it never estimates gear. Values older than300 ms or invalid replies clear the field.

The pressure reader uses the same read-only4205/4201 pair as the passing18 November car test. That prior test had120 valid/displayed pairs and owner-confirmed readable PSI; pressure calibration and load validation remain open. The new combined worker owns pressure sockets in a separate thread with a100 ms pair deadline, three-failure cooldown and an independent `.pressure.jsonl` journal. It joins the reader before display cleanup. The main RIC monitor and display writer remain on their original thread.

All11 combined loopback cases pass: paired/positive/vacuum, timeout, partial reply, slow pair, recovery, SIGTERM, factory yield, gear expiry and changing RPM. Every case verifies owned-resource cleanup; measured RPM sample gaps remain100 ms even on pressure failure. Gear expiry changes only its glyph area. Factory-feed callback tests verify opt-in GETs and invalidation; default V1 emits no new sport/gear requests. Eight preparation/runner tests cover bounded offline planning and preservation gates.

Private evidence: `outputs/v2-combined-final-integration-2026-12-01`, `outputs/v2-combined-gear-native-2026-12-01`, and `outputs/v2-combined-target-2026-12-01`. This evidence is separate from future car observations. Factory-controller binding for the settings menu remains unimplemented; saved steady/flash settings work through the existing runner.

Final full regression:51 socket cases pass (14 original V2,12 V1 fault/recovery,14 native-RPM V2,11 combined), plus bitmap/gear/feed unit checks. The unchanged008 receiver combined proof passes340 ACKs and six zero-pixel cleanup comparisons. No car connection or installed-file write occurred.

## Remaining telemetry and controller observation

Owner confirmed the car is disconnected on1 December; no live checks were attempted. The combined telemetry summarizer now reports raw gear-code counts and PSI availability/ranges alongside RPM/HP/TQ and cleanup. It deliberately leaves manual-car gear mapping, calibration and visual confirmation false. Use the same `summarize_v2_sport_trial.py` command above with `--provenance vehicle-unverified` for future car logs.

A separate audited QNX observer is prepared at `outputs/v2-controller-observer-target-2026-12-01/supra-v2-input-observer-qnx`. It accepts only `--observe-only SECONDS NEW_JOURNAL`, with1..30 seconds and a new0600 journal. Example after separately staging the reviewed observer in RAM: `supra-v2-input-observer-qnx --observe-only 30 /tmp/v2-inputs-new.jsonl`. It registers for Vehicle/controller message copies, records registry-source agreement and bounded payloads, and exits. It sends no MOST property commands, no display transactions and no input takeover. Registration alone does not guarantee delivery; an empty capture is not a successful controller verification. It can record controller behavior without pausing V1 because it never opens the HUD path. Transport and target execution still need verification.

The native settings plugin is a SEPARATE prototype, not part of the HUD RAM test installation. See the performance document for its build and limits. Do not interpret the receiver screenshots as proof that the head-unit HMI has loaded that plugin. Normal car testing continues with explicit saved `--shift-mode` settings.

## Native framework follow-up — 2 December

[Executed native callbacks and the remaining settings-page test/cleanup](V2-NATIVE-SETTINGS-VERIFICATION.md) distinguish the passing ARM dispatch/factory-boundary checks from still-unproved page discovery and XML admission. The separate native settings package remains uninstalled. The existing bounded HUD test and preserved V1 kit are unchanged.
