# Retained incident logs — 9 December2026

The pre-upgrade read-only collection preserves12 resident-session journals, their start metadata, current/previous worker and pressure journals, boost-error rotations, persistent fault records and original clock/health outputs. All12 retained trip journals parse without malformed/partial records in this snapshot. This does not prove every drive or event was retained. Several boot start records use an unset2000 clock; later valid event clocks are used instead. Today's target UTC clock agrees with the collection clock. Historical correlation is approximate and lacks synchronized incident video.

## Boost and gear outage

Retained generation10 has68 summarized boost-failure records from16:04:03–16:34:48 on8December, all `connect completion`, QNX errno261 (`ECONNREFUSED`). Generation11 has92 from16:39:21–17:21:52, with the same failure. Neither retained window records a boost recovery. Records can coalesce repeated failures; these counts are not total attempts.

These records establish that the diagnostic connection was being refused, before a pressure response could be acquired. Since gear shares that connection, a common outage can remove both readings. They do not identify why the vehicle gateway refused access, and they do not prove a corrupt gear mapping or a cable-disconnect dependency. The new shared-retry correction has offline evidence but has not demonstrated elimination of that physical refusal.

## Performance-row disappearance

| Approximate owner report | Nearby retained events, America/Chicago | Supported interpretation |
| --- | --- | --- |
|4:50 |16:49:25 and16:49:50 `rpm_transport:factory feed stale`;16:51:26 `RPM stale` |The worker exited through the stale-RPM path with cleanup proved; these are plausible nearby matches, not exact visual correlation. |
|5:18 |17:18:32 `factory_navigation_request`, exit0, cleanup proved |Recorded factory-handoff path. The tag alone does not prove the owner started a route. |
|5:19 |17:19:16,17:19:20,17:19:21 same handoff reason, exit0, cleanup proved |Repeated recorded handoffs; not evidence of a process crash signal. |

The late generation11 session ends at17:21:54 with `factory transport closed`, cleanup proved and resident termination. Its relationship to shutdown/disconnection needs context; do not relabel it a driving crash. The first-fault file is an older bitmap-pool incident and is not evidence of a new one.

The retained records establish more than one exit reason. Do not suppress factory priority or freshness guards to hide the symptom. The remaining cause questions are why the factory feed went stale and what original factory traffic caused the repeated handoff requests. Current journals do not capture every upstream event needed to decide those questions.

These older incidents are distinct from the newly installed2.1 candidate's blank extra readings; see [the bounded scheduling correction](PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md). Private original command outputs, hashes and derived event tables remain in `public21-car-20261209T163149Z`.
