# Track C: completion of the enumerated service-dispatch investigation

## Outcome

The identified stock service tables and the concrete ETS companion-client lead are now reconciled. They did not reveal a new external named-artwork admission or full-area consumer-binding operation. This completes the enumerated Track C method-table investigation; it does not establish that every possible receiver IPC interface is impossible or that V3 is ready for installation.

Docker stopped responding during this work. The final tests below run the original ARM instructions locally in Unicorn and do not depend on Docker. No paired-emulator display result is claimed for these tests, and no physical vehicle was contacted.

## Closing the ETS downstream gap

The previous 256-command run substituted downstream calls, so it only proved selection. The new `audit_ets_request_identity.py` follows all **61 generated request callees** reached by those commands through their original request setup and the original header-constructor stores at `0x16d96`.

All 61 write service **0x0101**, with method IDs exactly **1–61**, once each. The result is checked both from the constructor arguments and from its actual memory stores. In particular, the local `0x38` command calls `0x1937e`, which writes service `0x0101`, method **9** (echo array). The other test sequences do not expose another service through an unexplained request stub.

Only descriptor lookup `0x2a42a` and request-ID allocation `0x2e8bc` are substituted with success before the constructor. The test supplies stack-passed descriptors where required and stops after native header stores, before validation/transport. It proves outgoing request identity, not successful live delivery. Assertions enforce the exact component hash, all 61 request identities, and the complete method set. No sockets are opened.

The companion activation, closure and subscription operations are client lifecycle controls, not image-resource ownership operations. The subscription helper `0x280be` directly stores a byte at object offset `0xf8`; the start/close helpers manage the companion's workers and service state. Their complete operating-system execution is not claimed. The generated request boundary is now established independently of that lifecycle execution.

## Closing the conditional B005 callback gap

B005 is the compiled alternative to the Supra's B011 service, not a newly discovered active Supra endpoint. Its accepted method IDs and branches were already checked across all 65,536 IDs. The remaining callback bodies now have the following evidence:

| Callback address, Thumb bit removed | Evidence |
|---|---|
| `0x416736` | Native diagnostic identifies `requestCCMessage`; forwards through facade offset `0x59a64` to `0x417070`, which handles message IDs and delegates to existing check-control logic. |
| `0x416776` | Native diagnostic identifies `receiptRequestInstrument`; forwards to `0x4170e8`, which translates receipt fields into the existing event `0x71`. |
| `0x4166fc` | Native diagnostic identifies `requestCBSServiceHint`; forwards to `0x416e60`, which resolves the service-hint model and factory data. |
| `0x41daee` | Executed to return with original copy routines: response extent `0x464d4`; source unchanged. |
| `0x41dc00` | Executed to return with original copy routines: response extent `0x7602`; source unchanged. |
| `0x41dd00` | Executed to return with original copy routines: response extent `0x1ac8`; source unchanged. |

All three cached-response callbacks returned success. Every write was confined to the fixture response or stack; the source object was unchanged. The original ARM copy routine `0x39a968` executed in every case, with **no substituted calls**. These are response copies out of cached state, not incoming artwork registration. Fixture memory is explicitly not a live initialized service object. The other three wrapper/delegation findings are static evidence, not claimed live warning tests.

## Final coverage and limits

- Seven identified service validators: **458,752** method-ID checks in retained evidence. Six services are active for the Supra platform; B005 is conditional.
- 0101: all 61 receiver callback associations corrected and native setup verified; all 61 ETS request identities now independently verified.
- B006: accepted-but-unimplemented methods 17–24 reach the unknown-method path in the tested common ingress; 275 method/type cases retained.
- B009: the known handshake only.
- B00E/B006 existing image transports remain the previously demonstrated List/Guidance routes; no duplicate ordering or selector experiment was performed.
- B00A/B011: the prior vehicle-data, warning, receipt and cached-response findings remain applicable.
- B005: all six callback bodies now classified, with three native cached-response executions added.
- ETS: all 256 local command selections accounted for; generated calls resolve back to Testability rather than another artwork service.

There is no new candidate from these tables to send to the paired renderer. An internal function address, a passing validator, or a successful cached-response copy is not an external rendering interface. Full-area stock V3 remains unproved. Track A's incoming related firmware can provide genuinely new registrations or callers to compare; it should not cause the same Toyota method permutations to be repeated.

This is a bounded completion of the identified service-table work, **not a claim of exhaustive transitive analysis of every OS function or every possible transport**. The retained named-provider admission gap remains explicitly open.

## Reproduce and preserve

New tools:
- `tools/v3_evidence_audit/audit_ets_request_identity.py`
- `tools/v3_evidence_audit/audit_legacy_cached_responses.py`

Run with the exact-hash input components and explicit output paths. Private evidence is in `outputs/v3-track-c-receiver-2026-12-02/`: `request-identities.json`, `legacy-response-execution.json`, and `legacy-wrapper-semantics.json`. Previous failed/limited runs remain preserved. Source and reports belong in Git; original firmware and private captures do not.

V1/V2, original receiver firmware and the physical vehicle were not modified. Original-file preservation is verified again during archive creation.
