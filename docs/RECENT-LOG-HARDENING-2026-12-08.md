# Recent retained-log hardening review — 8 December 2026

The earlier December 7 incident review and December 8 trial-outage review were complete within their documented scopes. The newer timing/install collections had been checked primarily for timing and installation health, rather than a consolidated error review. This offline pass closes that review gap for the retained copies below. It does not establish that all drives were recorded or that intermittent faults are eliminated.

## Coverage

Read-only analysis used command provenance to select 129 successful original log/state copies from the December 8 V2.3 trial, persistence, RPM comparison and 2.0.1 installation collections. These reduce to 61 distinct file hashes, including 50 JSONL snapshots. Repeated trip events were deduplicated within generation plus startup wall/monotonic identity; nine retained resident generations are represented. A resident generation is not necessarily a drive. Five separately saved fault snapshots were also inspected, preserving their historical timestamps rather than counting old records as new incidents.

The original copies and prior recovery archives remain unchanged. The private audit records every source path, hash, target path and command number; a replay rechecks every input hash and reproduces the findings. It is under `outputs/recent-hardening-log-audit-20261208/`. Earlier raw collections not represented by these command maps remain covered by [December 7 analysis](V2-2-LOG-ANALYSIS-2026-12-07.md) and [December 8 trial analysis](V2-3-OFFLINE-COMPLETION-2026-12-08.md).

## Newly correlated mismatched diagnostic replies

Six retained failures in resident generations 4, 7 and 8 explicitly contain a positive reply for a different DID than the active request. These are pre-2.0.1 public 2.0/internal V2.3 records; they are not six failures observed in the newly installed 2.0.1 worker.

| Generation | Requested DID | Received DID | Recorded result |
| --- | --- | --- | --- |
| 4 | Gear 5940 | Ambient pressure 4201 | Gear reply rejected |
| 7 | Gear 5940, three distinct events | Ambient pressure 4201 | Gear reply rejected |
| 7 | Absolute pressure 4205 | Gear 5940 | Payload-length rejection |
| 8 | Gear 5940 | Absolute pressure 4205 | Gear reply rejected |

All six record `connection_reused:false` and a non-initial connection generation. In generation 7, at 306,003 ms an ambient request began, timed out at 306,088 ms, then a gear request at 306,091 ms received `6242016307` at 306,101 ms. At 634,976 ms a gear read timed out; the following absolute-pressure request received `6259400c` at 634,994 ms. These are original application-log observations, not reconstructed wire packets.

The current validators rejected each wrong reply rather than displaying it as the requested reading. The sequence is consistent with delayed replies arriving across request/reconnection boundaries, but does not establish whether the gateway, another participant or another mechanism produced them. A new TCP connection is therefore not evidence, by itself, that the next received diagnostic response belongs to the new request. Exact DID/service/length validation must remain intact; this finding does not justify ignoring arbitrary packets or extending stale-data lifetimes.

The strongest next hardening test is the observed timeout → reconnect → other-DID reply → recovery sequence, including both directions (pressure into gear and gear into pressure), using the existing diagnostic owner. Extend that control to optional standard metrics before public 2.1 qualification. The older generic wrong-DID/late-reply controls remain useful but are not a substitute for this observed cross-request sequence. This review changes no runtime code and claims no repair yet.

## Recovery, terminal state and logging

- Generations 4–8 retain pressure/gear connection failures and deadlines, with several subsequent recoveries. Persistent journals coalesce failures; failure-record counts are not total failed-attempt counts. Some generations end during an outage, so no unrecorded recovery is inferred.
- All six retained structured worker exits in generations 4–8 have valid outcomes and proven cleanup. Their worker reason is `factory_navigation_request`; independently, three resident terminal events record `factory transport closed`. That combination must not be simplified to either six crashes or six ordinary user navigation actions. Two other terminal events have an empty fault. Timing relative to shutdown/restart remains a separate correlation requirement.
- The inspected fault snapshots include earlier bitmap-pool refusal, RPM staleness and factory-transport closure; original event times and cleanup remain explicit. Copying these historical snapshots again does not create fresh incidents.
- No malformed complete JSON records or conflicting duplicate keys were found in the 50 distinct JSONL snapshots. Eight actively copied frame journals have one incomplete trailing line each; each was excluded explicitly. Historical trip generations 1–3 contain 187 equal-valued duplicate-key records across distinct snapshots, matching the old schema problem; no such duplicate-key records were found in generations 4–9.
- The retained trip records report zero dropped-record and persistent-write-error counters. This supports the inspected logging behavior, not lossless retention through all power interruptions. Newer structured exit records retain the actual reason and cleanup outcome, unlike older truncated exits.
- The short post-install 2.0.1 generation 9 window contains no recorded pressure/gear failures. Its installed timing observation remains separately documented. This is not a road-endurance or complete-boot guarantee.

## Decision

The latest available logs do contain an actionable additional hardening lead: response attribution after timeout/reconnection. Before adding more diagnostic traffic in public 2.1, reproduce these exact sequences and qualify recovery with strict validation, source timestamps and one diagnostic owner. Preserve factory-transport quarantine until its actual lifecycle context is established; do not weaken cleanup gates to hide a disappearance.

Installed 2.0.1, its saved settings and permanent startup are unchanged. No vehicle access, target execution, deployment, new firmware work or V4 change occurred. The missing Saturday drive history remains missing; these later collections cannot recover records that were not retained.
