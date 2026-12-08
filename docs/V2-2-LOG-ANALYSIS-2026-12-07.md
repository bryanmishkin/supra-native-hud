# Saved-log analysis — 7 December 2026

**V2.2 still had one measured boost dropout after the final restart: 24 consecutive unavailable frame records, about 2.4 seconds, followed by automatic recovery in the same worker.** Installation, menus, gear mapping and restart acceptance remain valid; uninterrupted boost operation has not been established. This analysis changes no installed files and used no car connection.

## Sources and method

Analyzed 82 original selected copies from `outputs/v22-car-install-20261207-184003/`, covering pre-install V2.1 records, the V2.2 trial boot and the final committed restart. Input SHA-256 values were checked before and after analysis. Repeated snapshots and repeated fault excerpts were deduplicated within their boot/event identities. Original command results and failed observations remain intact. The private reproducible analysis, exact path/hash/line provenance and cross-check are in `outputs/v22-log-analysis-20261207/`.

These are finite, non-atomic software records, not a synchronized display video or complete diagnostic packet capture. Head-unit wall timestamps below are reported Central times. The second session's initial wall clock was 2000-01-01; its later settled timestamps and boot-relative monotonic times are distinguished. No gap between snapshots is inferred to be continuous coverage. Existing `summarize_boost_diagnostics.py` independently agrees with the four failures and one recovery in the final-boot pressure journals.

## V2.2: measured final-restart dropout

At approximately **18:56:45–18:56:48**, the first worker after the final restart experienced this sequence:

| Boot-relative time | Recorded event |
| --- | --- |
| 46,187 ms | Gear read rejected a header with transmission kind `0x0041`, length 0, as `pressure frame length`. A valid neutral read follows at 46,292 ms. |
| 46,784 ms | Another gear read reaches its deadline after an acknowledgment; the retained payload is the request echo, not a valid gear response. |
| 46,887 / 47,094 / 47,297 ms | Three pressure 4205 header reads time out after 102/103/102 ms. |
| 47,033–49,378 ms | 24 consecutive frame records have `boost_visible:false`, while the same worker continues rendering. |
| 48,341 ms | Next pressure attempt fails in `receive`, saved errno254. No successful pressure response is recorded for this attempt. |
| 49,391 ms | A complete pressure pair is accepted; recovery records all four failures, with three coalesced in the persistent trip journal. |
| 49,479 ms | Numeric boost returns. |

The first unavailable frame to the next numeric frame spans **2,446 ms**. This is software frame timing, not a measured windshield exposure duration. The preceding numeric frame is at 46,932 ms. Pressure records show the last good pair retains its original 46,644/46,661 ms timestamps; the display correctly expires it rather than presenting stale pressure indefinitely.

The source's three-failure policy introduces one-second retry waits after the third and fourth failed attempts. Those waits contribute directly to this recorded outage. The freshness change in V2.2 bridges brief failures, but cannot hide this longer loss. A blanket stale-time increase would hide missing measurements rather than resolve their cause.

Gear and pressure problems occur together on the shared diagnostic acquisition path. That supports investigating a common transport/timing interruption; it does **not** prove the new gear polling caused the pressure failures. The meaning/source of the zero-length `0x0041` header is not established by these logs. The current parser rejects lengths below 2 before body handling; do not suppress that check or relabel this as a benign control message without a qualified contract. No original complete wire exchange was captured here.

The worker does not restart during the dropout. Its later clean exit at 68,097 ms belongs to the owner-requested navigation-yield test. Numeric boost subsequently advances after guidance ends. This event is boost unavailability, not evidence that the entire row flickered off.

Across saved frame windows: trial boot 1,586 distinct records, 1,582 numeric; four initial unavailable frames occur at worker starts. Final boot 441 distinct records, 415 numeric; besides the 24-frame outage, two initial frames occur at worker starts. These counts are not complete boot or drive durations. Trial readers report zero pressure failures in their retained cumulative summaries; the final boot reports four.

## V2.1: newly retained pre-install failures

The evening pull preserved a **different, Monday late-afternoon boot**, not the four Saturday trips. Its reported events are:

| Central time | Evidence |
| --- | --- |
| 17:24:37 | Worker start 35 exits for `RPM stale`; cleanup verified. |
| 17:39:05 | Worker start 45 refuses occupied tach bitmap `0x01000008`; no images created, cleanup verified. |
| 17:41:11–17:43:19 | 123 consecutive retained pressure attempts, cycles 98–220 of one reader, fail at connection completion with errno261; no recovery in this retained window. |
| 17:43:20 | Worker start 48 exits; factory transport is closed. The resident records a terminal quarantined state with cleanup proved. |

The final acceptance snapshot records 48 starts and 41 clean stops. Those counters are not 48 crashes, and radio/navigation commit counts are not a count of human popup actions. Fault snapshots alone cannot identify every disappearance or whether the final transport closure coincided with normal shutdown. They do establish whole-row stop/restart mechanisms separate from boost-value loss.

The fault excerpts contain 491 distinct complete frame records, all without valid boost. Several windows also retain RPM readings above 2,000; this is not just a collection of engine-off pressure samples. These excerpts are discontinuous and do not establish a complete drive duration. Saturday remains separately preserved in the [earlier incident bundle](V2-1-SATURDAY-LOGS-2026-12-07.md); its missing pressure history was not recovered by this pull.

A later V2.1 wake immediately before installation shows about 7.7 seconds from its first unavailable frame to numeric boost, with nine recorded failed attempts followed by recovery. That startup window is distinct from the sustained late-afternoon failure.

## Gear, handoffs and retained logging

The trial journal contains valid neutral and 1–6 change events. It also records 23 transitional/unknown observations as unavailable rather than inventing a gear. No valid reverse change event survives in this particular finite journal; the owner's N/R/1–6 display confirmation and the prior direct reverse qualification remain separate evidence. Two transient gear read failures occur during the final-boot diagnostic disruption described above.

The two persistent resident sessions contain 133 and 19 complete event records. There are no malformed/partial JSON lines in the selected JSONL inputs and no reported journal drops or write errors. The first session survived the final restart; the second session was created afterward and both were present in the final copy. This does not prove complete retention through arbitrary power loss or 16 future drives.

**A specific logging defect is now demonstrated:** all six retained V2.2 worker-exit entries save exactly the first 1024 bytes of `worker.result`. Native DSI startup chatter fills that prefix, excluding the final structured reason and cleanup result. `tools/supra_resident.cpp` currently uses `text.substr(0,1024)` before independently parsing the full result for runtime recovery. Therefore runtime cleanup decisions still use the full text, but the retained exit record is inadequate for later diagnosis. Preserve parsed `WorkerOutcome` fields and a bounded tail in a subsequent candidate.

The trip wrapper also repeats timestamp keys already supplied by boost events. All 113 duplicate-key lines in the selected copies have equal values; no conflicting value or parse failure was found. This is a schema-quality issue, not evidence of corrupted readings.

## Concrete next engineering work

1. Reproduce the exact final-boot sequence offline, including the rejected zero-length header, deadlines, receive failure, two backoffs and recovery. Establish the transport/control-message contract before any parser change; preserve genuine rejection and stale-data behavior. Investigate acquisition/session timing rather than claiming larger display freshness fixes the connection.
2. Store parsed worker reason, frames and cleanup status as separate bounded trip fields, with the useful result tail. Verify it using the captured startup-chatter prefix and terminal result, so the actual exit reason survives.
3. Preserve trip generations and monotonic correlation; eliminate duplicate keys in a future logger revision. Keep raw pre-install fault evidence distinct from new V2.2 trips.

No application change or deployment was made during this analysis. Long disconnected-drive reliability remains open; the previous short ENET-unplug observation did not reproduce boost loss. The installed V2.2 continues unchanged, with repaired-V2.1 rollback intact.

## Verified recovery

The [private analysis supplement](https://drive.google.com/file/d/1ZKCsgLodG7iEl98TIwesdkrs59T2FlWZ/view) preserves the analyzer, derived frames/events, source manifest, cross-check and report at `861af33bc6d5490cee0feda37c81ec6be6d766d5`. ZIP77,226 bytes, SHA-256 `b5f01d90fe984f775f9950b63ce1dd748ab4a71223cd017aef8cd4cd1b7d7215`; all17 mapped payloads passed fresh-download length/hash and CRC verification, with owner-only Drive metadata. Use it with the [verified original installation archive](V2-2-INSTALLED-BACKUP-2026-12-07.md). Later wording clarification: session1 survived restart and session2 was created afterward; the archived phrase “both sessions survived” should be read as both present in the final collection. No measurements changed.
