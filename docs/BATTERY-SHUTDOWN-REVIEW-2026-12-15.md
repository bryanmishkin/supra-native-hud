# Battery warning and HUD power lifecycle — 15 December 2026

The owner reports a new battery warning since public 2.2, with details recalling
electronics not stopping properly. The exact warning text, event time and parked
accessory state are not yet available. Treat this as a possible shutdown problem,
not a diagnosed battery fault or a proven HUD regression.

**A concrete application gap is confirmed:** neither the released telemetry feed
nor its supervisor consumes a qualified ignition/sleep state. Valid zero-RPM
replies allow requests to continue until another stop condition or process exit.
An explicit stop succeeded in three host-worker tests. Those results do not show
that the factory sends that stop during normal shutdown, or that the vehicle
fails to sleep. The operating system may terminate the application as part of its
own power transition; that boundary has not been captured.

Installed public 2.2.0, firmware, settings and startup are unchanged. The prepared
2.2.1-candidate display correction is also unchanged and **is not a battery or
sleep fix**. Only research tests and documentation changed in this investigation.

## Released source and the 2.2 comparison

The host worker was compiled from `v2.2.0` at
`b08d6790df767f5eedc36ea5464c42c1e6f2ceb9`. Its production `src`, standalone worker
and NBT inputs match compiled-pair source
`e04b746409422de748e760219607b7271c5044c9` byte-for-byte. The host build substitutes
the existing disclosed DSI fixture, uses loopback display services and the released
10 ms minimum RPM request spacing. It is not the target QNX binary executing.

| Source boundary | Observed behavior | Shutdown implication |
| --- | --- | --- |
| `Feed::poll`, `src/factory_rpm.cpp` | Process-lifetime detached thread; registration/registry/subscription and response pacing govern requests. Zero RPM is valid. | No explicit vehicle-power gate. A responsive provider can sustain Gets at zero RPM. |
| Sport acquisition | Combined worker opts into units/scales and sport percentages even in Shift cue only. | Optional traffic remains in a view that does not display it. Existing demand-driven work is separate. |
| `AsyncBoost`, `src/async_boost.inc` | Selected metrics control diagnostics; shutdown joins its owner thread. | Shift cue + Ramp still requests gear at zero RPM. Joining this reader is not a shutdown of the separate factory-feed thread. |
| `Resident::spawn/reap`, `tools/supra_resident.cpp` | Factory lease, preference, cooldown and quit govern starts. Clean input/display failures can restart a worker; stuck diagnostic recovery also restarts it. | Factory display availability is not an established vehicle-awake indication. Recovery must eventually respect a qualified shutdown signal. |
| `tools/persistent_boot_gate.c` | Separate resident session/process, original factory executable preserved. | Resident lifetime is not tied directly to the parent factory process lifetime. No explicit power callback is present here. |
| Explicit termination | Worker handles signal, stops its async reader, removes owned display resources and exits. | The ordinary healthy-reply path cleans up; blocked native I/O and actual factory power transitions are not represented by this test. |

The absent power gate is older than 2.2. [V1 cold-start evidence](V1-COLD-START.md)
already records advancing zero-RPM frames after engine-off and a dark iDrive
screen, while maintenance access was still connected. That was explicitly an
engine-off transition observation, not proof of completed electrical sleep.

Public 2.2 added timing evidence, bounded diagnostic process recovery, a faster
first qualified RPM retry, fresh-cache correction and correlated late-display-read
recovery relative to public 2.1.1. These can change the duration/pattern of activity
during an outage. They do not newly introduce all zero-RPM polling. A history of
earlier successful drives does not establish that earlier builds slept correctly.
No causal attribution to the owner's new warning follows from this source diff.

The prepared frame-stability candidate leaves the feed, async diagnostic owner,
supervisor and boot gate exactly equal to public 2.2. Its complete local package
still hashes to
`eabf774d90fea31aed27c440dd3ea98465e5c595159a820fecdb3eea3e2e5716`.

## Executed host characterization

`tests/power_lifecycle_characterization.py` uses the actual released worker with
valid modeled zero-RPM replies for three seconds, then sends SIGTERM only to its
owned child. No ignition/sleep message is invented and no real interface opens.
All three cases remained running until the explicit stop, released their complete
modeled resource ownership, exited successfully and ceased logging traffic.

| View | RPM requests | Sport requests | Diagnostic requests | Signal to host exit |
| --- | ---: | ---: | ---: | ---: |
| Dashboard | 183 | 33 | 78 | 3.942 ms |
| Shift cue only | 208 | 36 | 0 | 4.468 ms |
| Shift cue + Ramp | 210 | 38 | 30 | 3.132 ms |

All received RPM values were zero. Different request totals include startup and
host scheduling; they are not physical bus-rate measurements. Exit timings are
host fixture results, not vehicle power deadlines or a guarantee under every I/O
failure. Zero RPM is also possible with ignition on, while selecting a gear parked,
or during other ordinary states. **Do not implement shutdown by treating zero RPM
as ignition-off or vehicle sleep.** A dark shift cue is not an inactive worker.

Reproduction, with an existing host build using
`tests/factory_rpm_timing_boundary.cpp` and the released production source:

```text
python3 tests/power_lifecycle_characterization.py --worker HOST_WORKER --profile PRIVATE_PROFILE --out NEW_OUTPUT
python3 tools/audit_retained_power_evidence.py --recording ORIGINAL_14_DECEMBER_SESSION --out NEW_OUTPUT
```

Each output path must be new. The private receipt retains the exact build command,
compiler, input identities, original test logs and output hashes. Host executable
SHA-256: `d5c7dc3c0b8dc4ddc717b67900bc95567a40b2048d809d42953bc387b05c2198`.

## Retained evidence and its limits

The retained 14 December pre-trial collection was reverified against all **346
stdout/stderr hashes**. The system log, process list and system-directory output
were also reverified. No identified battery-warning event or undisturbed locked
shutdown interval is present in this selected evidence.

The pre-trial `previous.jsonl` contains 246 zero-RPM rows at sample times
33013–36149 ms, spanning 3.136 seconds near boot. That proves acquisition/drawing
at zero RPM, not parked battery consumption. File SHA-256:
`aff39e4118c9da9e865e6283cb40ec9cf5f7bd38c7bc9dff91f74d3ee5104d5e`.

The post-trial system log contains two battery-related lines in an iAP2 phone
accessory exchange. The value 84 there must **not** be reported as vehicle battery
state of charge. The log is from a subsequent boot, with an initially unsynchronized
clock; it cannot reconstruct the preceding shutdown. SHA-256:
`974468860358e3f2a2619f098871e99d6807adb819d7e4974d3e99146726b331`.

The actual process list establishes `/opt/core/bin/OnOffHuOmapApp` and its
`PowerStateControllerJacinto.DSYSLifecycleControl` mapping to
`PowerStateController.DSYSLifecycleControl`. This is a concrete lifecycle owner
to inspect if an application power-state input is needed. Existing package-control
research does not qualify an observable power-state contract for the HUD. A name
or mapping alone is not a supported subscription or shutdown command. No service
was invoked, changed or stopped.

## Next authorized car session

The existing [logs-first handoff](NEXT-22-STABILITY-UPGRADE-2026-12-14.md) still
applies. Before any normal restart, preserve the warning text/details, approximate
warning/parking/start times and whether ENET or another OBD accessory stayed
attached while parked. Record any displayed Check Control identifier. Do not clear
the warning or stored faults as a diagnostic shortcut.

Run the prepared read-only collector first: all surviving HUD sessions, process
and clock context, existing system log and bounded regular crash/persistence files.
Those commands are already qualified and need no new target recorder. Preserve
zero-RPM activity, worker generations, restart/cooldown events and the final entries
of each session, without treating a missing final row as proof of a clean shutdown.

Vehicle energy-management fault/history information is a separate evidence gap.
If the available diagnostic application exposes a documented read-only energy
diagnosis/fault-history report for this exact car, preserve it without clearing or
changing anything. Such support has **not** been qualified in the HUD collector;
do not invent a diagnostic identifier or claim the collector retrieves it.

An awake ENET maintenance session cannot by itself establish an undisturbed parked
sleep transition or resting-current draw. A future controlled shutdown comparison
would need owner authorization, no connected maintenance activity, documented
vehicle power-state evidence and a defined observation method. Do not promise a
fixed wait duration proves sleep, or that turning the dashboard setting Off stops
the entire resident. Keep that separate from the short logs-first upgrade visit.

## Decision

We have a testable power-lifecycle gap and explicit-stop cleanup controls, not a
confirmed battery-drain root cause. The immediate useful next evidence is the
actual warning and surviving shutdown/power history. Do not silently add an
RPM-zero timer, weaken diagnostic ownership, alter startup or claim the prepared
display correction fixes this warning. Installed software and the selected upgrade
package remain unchanged.

Source/tests are committed at `5275cce5e7446997afc654ef9d281b18e6dd2f3d`.
The private M31 archive and cumulative artifact index were uploaded and downloaded
again; the archive hash and all 36 member hashes match. The source snapshot also
matches that exact Git commit. [Recovery verification and private links](evidence/battery-shutdown-private-recovery-20261215.json).
