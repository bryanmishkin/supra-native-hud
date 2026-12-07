# Original manual-gear signal verified while parked

**DME12 read225940 returns the actual selected manual gear on this Supra.** Owner-confirmed cluster N, R and1–6 each matched10 original consecutive readings, with a second10-reading neutral window after returning from reverse. Movement/speed inference was unnecessary. Installed V2.1 and its disabled mapping remain unchanged; this is source qualification, not a HUD gear installation.

## Original contract and mapping

The prepared [bounded diagnostic tool](../tools/manual_gear_diagnostics.py) was reused without changing its identity or response validation. Each successful run first read F101 and matched exact historical SHA256 `ed2f4f5aa3d632b0de52b0ef08ccf83ed1dd1ae76169cd4e7f88a9753fa19339`. Raw source/parser evidence remains in the [candidate report](V2-1-GEAR-DIAGNOSTIC-2026-12-04.md); that report's no-original-reply statement is now historical.

| Owner-confirmed cluster | Original5940 reply | Complete stable readings |
|---|---|---|
|N |6259400c |10 initially,10 on return |
|R |625940c0 |10 clean repeat;2 earlier incomplete-window positives |
|1 |62594081 |10 |
|2 |62594082 |10 |
|3 |62594084 |10 |
|4 |62594088 |10 |
|5 |62594090 |10 |
|6 |625940a0 |10 |

Nine complete windows contain90 valid5940 readings; two additional reverse positives survive in the failed control. Successful single-query measured wire round trips span12.63–23.13ms in these finite runs. This is not sustained production polling or a promise that adding this query cannot affect boost timing.

Raw5881 returned00 for N and every forward gear,07 for reverse. It is not a substitute for5940. Raw4150 records were preserved without guessing variant offsets. F197 consistently returned negative7F2231; that does not invalidate the separately accepted5940 replies. Public diagnostic-definition revision compatibility remains narrower than a full SGBD match.

## Failed controls and ownership

1. Engine-off/cluster-blank initial F101 timed out. Exact identity was not established, so **zero sensor requests were sent**. The tool's generic identity error text does not establish a changed ECU. Failed records and manifest are retained.
2. After the owner woke the car and confirmed cluster N, identity and ten neutral reads passed.
3. First reverse window returned two correct values, then connection reset on the third read. A separately sampled acceptance record showed V2.1 had resumed; the gear connection received an ambient-pressure4201 reply while waiting for5940, followed by the retained connection-control records. This supports diagnostic-client contention, not a gear-decoder failure. It is not an atomic proof of which connection caused the reset. The earlier user-facing description of this as a timeout was corrected after inspecting the exact reset record.
4. Owner reactivated ordinary navigation guidance. All subsequent held-position runs used an additional read-only acceptance check and refused to send diagnostics while the installed boost worker was running. All eight forward/reverse/return windows then completed without transport failure. The collector always preserved the existing fixed allowlist and identity gate; no sessions, unlocks, adaptations, writes, sweeps or resets.

The tool ran on the Mac. No target probe was deployed. Original ordered wire bytes, UTC/monotonic times, held labels, partial failures and hash manifests are private under `outputs/manual-gear-car-20261207/`. Owner described the later power state as “Car on” and confirmed each cluster label; do not label those successful runs engine-off solely from the earlier request. Subsequent RPM records show the engine idling.

## Return and next implementation

Owner ended guidance and confirmed V2.1 returned, both displays normal. Final machine snapshots show worker start3 running/available, not quarantined, with heartbeat1074552→1075634 and RPM-input sample1074488→1075652. No restart, installation, startup change or mapping enable occurred.

Implement5940 in the **existing asynchronous diagnostic owner**, not a competing second production client. Reuse the strict decoder, freshness/invalid handling and V2 gear slot; qualify scheduling with the pressure pair, stale/recovery behavior and factory arbitration offline before an upgrade. Actual03/30 neutral-gate variants, transitional states, shifts under motion and target HUD gear rendering were not tested here. A source matching the cluster does not by itself establish production timing or display integration.

MOST startup capture was explicitly deferred as unqualified before this separate gear observation. No captured startup registry or graphics-provider discovery is claimed. See [private recovery](V2-1-CAR-EVIDENCE-BACKUP-2026-12-07.md).
