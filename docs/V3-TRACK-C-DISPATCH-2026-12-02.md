Current Track C outcome: [completed enumerated service-table checks](V3-TRACK-C-CLOSURE-2026-12-02.md). All 61 ETS request identities resolve to Testability; the six conditional B005 callbacks are reconciled, including three native cached-response executions. No new external full-area artwork interface was demonstrated. Full-area V3 remains unproved; V1/V2 and the car are unchanged.

Earlier reports below are retained as historical evidence; the closure report supersedes their partial-coverage status.

Latest Track C: [local receiver and alternative service audit](V3-TRACK-C-LOCAL-RECEIVER-2026-12-02.md). Stock ETSClient receives the traced fixed test commands;256 command selections checked with explicit callee substitutions. Conditional B005 adds65,536 validator checks and six request branches. No new artwork-binding candidate; exhaustive transitive-call analysis is not claimed. V1/V2 and car unchanged.

Update: [corrected Testability callback mapping](V3-TRACK-C-CALLBACK-CORRECTION-2026-12-02.md). All61 mappings now verified through native call setup; earlier37–61 labels were inferred in the wrong order. This closes that mapping gap, not all transitive semantics or external full-area binding. V1/V2 and car unchanged.

# V3 Track C: native service coverage and limits

## Completed checks

Exact 008 application SHA256: `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`.

All 65,536 method IDs were executed through each of six original native validators: 393,216 checks. Request selection was checked at 105 switch cases; three are validator-rejected, so 102 are accepted case selections. These tests stop before body parsing and do not establish external transport or rendering.

| Service | Validator-accepted methods | Finding |
|---|---|---|
| 0101 | 1–61 | Typed test/echo, network, subscriptions and test fields. Callback association remains partial; see limitations. |
| B00E | 1–5, 7–11 | Eleven switch cases selected; method 6 rejected. Existing List paths are not newly demonstrated. |
| B006 | 1–4, 7–24 | Methods 17–24 pass validation but reach the unknown-method response. |
| B009 | 1 | Existing two-field handshake; no additional method accepted. |
| B00A | 1–8, 17 | Cached values, consumption reset/scaling, no-op. |
| B011 | 1, 2, 6–8, 14–15 | Check-control/CBS, instrument receipts, default symbols and cached responses. |

## Guidance outer ingress

275 bounded native cases (25 methods × 11 message types) reconcile the validation/implementation mismatch. The common outer dispatcher invokes the validator, then its message-type gate, then the same request dispatcher for all accepted types. Methods 17–24 take the unknown-method error path, not a hidden bulk handler. Later virtual slots resolve to the ARM deleted-virtual runtime failure, not working callbacks or no-ops.

This begins after service/version validation and stops at response/logging boundaries. It is not a paired transport replay and does not exclude other entry points.

## Vehicle and warning callbacks

All 16 accepted B00A/B011 methods were reconciled to their actual cases. Seven pure getter/no-op callbacks executed without intercepted calls: source state unchanged and only expected output copies. Existing message IDs/database lookups do not supply custom pixels, named package registration or consumer replacement.

## Incomplete coverage

The 0101 callback artifact contains 61 names, but reachable slot loads are confirmed only for methods 1–36; methods 37–61 have empty slot-load findings. Those empty results are not proof of absent calls. The owner run was terminated by a service cybersecurity warning before completing its reconciliation. Its partial output is preserved; the rejected run was not relabeled or retried. Separate Guidance and B00A/B011 tasks had already been assigned independently and completed.

No exhaustive indirect-call or whole-receiver semantic coverage is claimed. No new externally usable large-area artwork method was demonstrated.

## Reproduction and evidence

Source: `tools/v3_evidence_audit/audit_receiver_dispatch.py`, `guidance_outer_audit.py`, `audit_b00a_b011.py`; partial `trace_testability_methods.py`.

Private outputs: `outputs/v3-track-c-2026-12-02/`, including native-method coverage, Guidance outer cases/conclusions, callback evidence and the partial testability report. Original firmware, V1/V2 and the physical vehicle were not modified.
