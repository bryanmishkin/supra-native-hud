# Installed 2.1 road failure — approximately 3:23 p.m. Central

The owner reports that boost and gear worked and looked good for roughly the first mile, then the performance row disappeared and did not return by approximately 15:23 on 9 December. The owner subsequently confirmed that only our performance row disappeared; the factory speed display remained visible. This is a road-stability failure report. It does not establish a process crash signal or its cause. No logs from this event have been collected. [Owner report and source identities](evidence/road-failure-20261209-1523.json).

Ramp deployment is on hold. Preserve its prepared package and exact 2.1 rollback. Do not install Ramp as an attempted repair: it changes the layout/menu, not this supervisor's recovery behavior. Installed 2.1, settings, permanent startup and receiver remain unchanged.

## What the unchanged installed source establishes

The current resident, outcome parser and factory lease/stream code match the immutable `v2.1.0` source. Clean, attributed RPM failures retry after 1, 2 and 4 seconds, then every 30 seconds. They do not exhaust a three-attempt recovery budget in this build. A terminal crash signal, malformed/missing worker result, unverified cleanup or loss of factory-state visibility can quarantine the supervisor. An observed shared factory TCP closure ends it; with proven cleanup that is boot-local inhibition, not automatic reconnection during the same boot.

The older retained original `BOOT_INHIBITED: factory transport closed` and corresponding fault snapshots belong to the December 8 session. Earlier disappearing-row reports also included clean stale-RPM exits and acknowledged factory handoffs. They demonstrate distinguishable failure paths, not the cause of this new event. Do not remove ownership/freshness guards or broaden automatic recovery based only on visual absence.

## Next authorized collection, before restart

Reuse the established read-only collector and current installed identity, capturing small fault/state files first: `disabled`, `enabled`, `last-resident.status`, all four `fault-recent` slots, current `resident.status`, `resident.stderr`, `acceptance.json`, `admission.json`, `worker.result`, `worker.stderr`, `last-result` and heartbeat. Preserve process identity and car/Mac clock correlation. Copy the current/previous worker and pressure journals, persistent boost-error rotations, retained trip journals, original startup capture and any saved failed factory request/reply bytes. The older `fault-first.json` must not be mistaken for the newest incident.

An unhealthy HUD is expected during incident collection; it must not prevent copying fault evidence. Verify the installed files without requiring a running worker. Retrieve originals and hashes before any stop, restart, fault clearing or upgrade. Use the existing access workflow only after a new authorized parked connection; none was opened for this investigation.

The decisive distinction is worker exit signal/result versus supervisor fault/boot inhibition versus a live supervisor waiting for valid factory idle or an owner setting. The current evidence cannot select between them. Any stabilization change must target the observed path and retain exact cleanup/factory-priority behavior. The first-mile success supports metric availability during that interval; it does not qualify road endurance.
