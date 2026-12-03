Current Track C outcome: [completed enumerated service-table checks](V3-TRACK-C-CLOSURE-2026-12-02.md). All 61 ETS request identities resolve to Testability; the six conditional B005 callbacks are reconciled, including three native cached-response executions. No new external full-area artwork interface was demonstrated. Full-area V3 remains unproved; V1/V2 and the car are unchanged.

Earlier reports below are retained as historical evidence; the closure report supersedes their partial-coverage status.

# Track C: local command receiver and alternative service follow-through

## Result

The missing local receiver is present in exact008 component `5ffc-49510000.bin`, the ETSClient application. Its socket setup explicitly uses port5010 at0x10906 and its receive loop dispatches the first command byte at0x109a4. This links the previously traced main-application producer to a stock companion component rather than an invented missing graphics service.

The producer's four constants map to consumer operations:

| Byte | Consumer branch | Observed operation |
|---|---|---|
| 0x6f | 0x109cc | Client activation helpers27ae6/27c2e |
| 0x71 | 0x109ac | Client close27c38 and subscription flag0 |
| 0x67 | 0x109ea | Subscription flag1 via280be; native helper writes object+0xf8 |
| 0x38 | 0x10a00 | Fixed echo-array test descriptor and call1937e |
| 0x66,0x6d | later receive branches | Additional local test sequences; not forwarded by those four producer wrappers |
| Other250 byte values | loop tail | No selected test branch; return to receive after common delay |

All256 byte selections were executed through original dispatcher instructions. Seven distinct call signatures occur, including the default. Every path returned to receive after the harness was supplied with the required floating-point context and BSS. The initial incomplete run is preserved. The fixed test-data constructor195e2 executes natively; other calls are recorded and substituted to return1. This is selection coverage, NOT full client execution, transport replay, service startup proof or visible graphics. No sockets were opened. Both the script and evidence state those limitations.

The echo-array producer copies data to its response and sends only a fixed command to this companion. This traced chain does not deliver custom image bytes to the named provider. The local test-sequence branches are not evidence of an arbitrary graphics operation merely because they exercise many service calls.

## Seventh, alternative service table

The earlier six-service audit covered the actual Supra platform registry but omitted its compiled alternative B005. Original constructor4162d0 installs vtable0xc10074; validator41c326 accepts exactly methods1,2,6,7,8,14. All65,536 possible method IDs were tested and all six accepted request branches verified. On platform2 the existing registry selects B011 instead. This audit did not alter platform coding or advertise B005 to the vehicle.

## Track C coverage boundary

- Seven identified service validators: complete16-bit ID coverage (458,752 checks total across retained runs).
- Actual Supra services: 0101/B00E/B006/B009/B00A/B011.
- Conditional alternative: B005, now included.
- Testability61 callback targets: resolved and native-setup verified in the prior correction.
- Guidance17–24: accepted by validator but return unknown-method in tested common ingress.
- B00A/B011: actual vehicle/warning callbacks reconciled, with pure callback checks retained.
- ETS local producer/receiver: linked; all256 command branches covered with explicit callee substitutions.
- Existing List/Guidance rendering, lifecycle and cleanup proofs remain in the path register. Eliminated ordering/selector tests were not repeated.

This exhausts the enumerated method IDs and local command-byte selections. It does NOT prove exhaustive transitive analysis of every callee, every other IPC service or all possible stock receiver interfaces. No new concrete image-admission, ownership or scene-binding operation was identified in these checks, so no speculative paired rendering request was invented. Full-area stock V3 remains unproved. Track A's actual related binaries are still needed for its comparisons.

## Reproduction and preservation

Tools: `tools/v3_evidence_audit/trace_ets_local_commands.py` and `audit_legacy_kombi.py`; exact input hashes are enforced. Private evidence: `outputs/v3-track-c-receiver-2026-12-02/`. No original firmware, installed V1/V2 or physical vehicle changes. No live vehicle connection.
