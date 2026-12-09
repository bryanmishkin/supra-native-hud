# Public2.1 candidate installation — 9 December2026

The reference car has the public2.1/internal2.4 candidate worker and menu, with permanent enable verified before one owner-operated restart. The owner confirmed the HUD returned normally. **Acceptance is incomplete: the owner then reported all five new diagnostic fields blank.** This is not a qualified public release. Published2.0.1 and its exact rollback remain unchanged.

## Completed vehicle work

- Logs first:186 read-only commands retained7,822,706 bytes before any replacement or restart. Original outputs, command provenance and hashes were saved privately. The pre-upgrade archive passed owner-only Drive metadata and complete downloaded/member verification.
- Exact installed2.0.1 baseline and menu identities passed. The candidate worker loaded on QNX and passed its ordinary and diagnostic-format self-checks without diagnostic vehicle I/O.
- The first host diagnostic comparison expected the older JSON schema. The target output was valid; comparison was corrected for five fields verified against the candidate source. The failed host comparison and original output were retained. No candidate bytes were changed to pass it.
- Existing2.0.1 stopped with verified cleanup; owner confirmed row gone and both displays normal.
- Candidate worker and five-file native menu were installed using the existing transaction controllers. Menu storage was restored read-only. Exact previous worker/menu rollback was retained.
- Existing permanent enable and seven preference paths were compared byte-for-byte before activation, including absence of the new profile. Activation used the permanent path, not a one-boot trial. No firmware, coding or startup-configuration edit was made.
- Owner performed the normal restart and reported “HUD normal, guidance active.”

| Identity | SHA-256 |
| --- | --- |
| Installed candidate worker | `0e2cf7dadc91ddc6b192b500f9f062ea4b8204f0cd763d4e38f54377a4ec862a` |
| Unchanged resident | `bef7f6faff2c648566ac0959dc0c93a65a845d73ce3317793a85c5af0f2805af` |
| Exact2.0.1 rollback worker | `9e76ee379ebd3b189bf554b00fe2b0351cebf988d314a7614e100bdd3b815bf6` |
| Installed candidate menu library | `00106ef7ed7999c6b5cc3683eabec4a72f1715927b2868e9b6e44c327c79bbce` |

## Failed acceptance and connection boundary

The owner named oil temperature, coolant temperature, system voltage, road speed and atmospheric pressure as blank. These are exactly the five added service01 readings. Original metric values after restart were not separately confirmed in the reply. Do not claim they were checked.

The existing connection utility failed to reopen access after restart, and ordinary authenticated SSH was refused. Consequently **post-restart worker identity, advancing heartbeat, preference bytes, new diagnostic requests and new error logs were not retrieved**. Pre-restart activation verification and the owner's visible restart observation remain separate evidence. New menu selections can legitimately change preferences; a later comparison must distinguish those changes from upgrade mutation.

All experiment-owned host connections/relays were confirmed finished, with no remaining owned control socket, at10:52:46 America/Chicago. The owner was told they could unplug and leave. No additional vehicle changes, restart, prolonged test or silent rollback followed the failed acceptance. The installed candidate remains installed; do not assume that the subsequent offline correction is on the car.

## Offline follow-up

[Metric scheduling correction](PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md) reproduces a real starvation defect and correlates its prerequisite with286 original pre-upgrade diagnostic sequences. This is strong support for the new blank-field failure, but no post-upgrade request log was obtained to prove it is the only cause. [Incident-log review](INCIDENT-LOG-REVIEW-2026-12-09.md) separately covers the earlier boost/gear outages and reported row disappearances.

Private session: `public21-car-20261209T163149Z`. Preserve the original outputs, failed attempts, activation record, owner observations and final disconnected state. Next vehicle work requires fresh authorization; begin with surviving2.1 logs and exact installed identity. A worker-only correction may be appropriate after qualification. Do not repeat a full menu installation automatically.

The [verified private recovery record](evidence/public21-car-recovery-20261209.json) covers all2,006 logical files and312 unique content blobs after full downloaded verification. Raw vehicle outputs and exact target bytes remain outside Git. The content-deduplicated archive supersedes the oversized split archive as the verified recovery; earlier attempts remain retained.
