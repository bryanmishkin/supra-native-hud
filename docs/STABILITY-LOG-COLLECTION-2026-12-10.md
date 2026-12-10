# Stability log collection — 10 December 2026

The authorized logs-only visit completed at approximately 8:49 a.m. America/Chicago. Original evidence is retained privately in `outputs/stability-car-20261210T144910Z/`. The installed repaired 2.1 build, saved settings and permanent startup were not changed. No restart, installation, diagnostic exercise or vehicle drive was performed by this collection.

## Connection and collection

The current Ethernet address differed from the prior session. Initial default route lookup selected Wi-Fi; an explicitly Ethernet-bound connection to the known diagnostic gateway succeeded, and the subsequent host route selected Ethernet. No Wi-Fi setting or persistent route configuration was changed. Bavarian still contained the separate head-unit SSH address in its gateway field. Correcting that field to the retained diagnostic gateway allowed the application to report SSH enabled. Its subsequent head-unit-location query was reset by the peer; this was retained as a failed lookup, not treated as failed SSH enablement.

The existing connector was copied into this private session with the current Ethernet source. The saved authentication helper and strict known-host checks were retained. Authenticated SSH master verification succeeded. The dedicated `collect_hud_stability_logs.py` then executed its prepared read-only inventory; no new code was uploaded to the head unit.

| Result | Observed evidence |
| --- | --- |
| Planned/completed records | 139/139 |
| Successful records | 127 |
| Missing-file observations | 12, representing 9 distinct paths |
| Read failures/timeouts | 0 |
| Returned stdout bytes | 9,016,597 |
| Raw output/error hashes verified | 278/278 |
| Collection duration | 6.33 seconds |
| Expected installed binary/menu/configuration identities |All matched the current repaired baseline |
| Retained trip files |Index plus 16 start files and 32 journal segments |
| Permanent enable |Present in both snapshots with identical bytes |
| SSH shutdown |Owned master exit 0; subsequent check failed as expected and its socket was absent |

Missing observations concerned inactive activation markers, the temporary `resident.status` path, and the optional coverage-failure/request/reply artifacts. The exact paths and repeated observations remain in the private manifest. They were not transport failures. Absence of these optional files does not prove that no failure occurred during the drive.

All current and rotated worker/pressure journals, both persistent boost-error rotations, all retained trip slots, existing fault records, settings, process/network/storage context and installed identities were preserved. No surviving log was cleared or consumed. The collector records original bytes, return codes, local wall/monotonic brackets and hashes for each read.

The collection manifest SHA-256 is `67f2022acfa7331130909f17daade06d3bf61b0a2947538a3d6cd25504de1753`. The independent session hash manifest is `af044b19e0fe4d46f98a961e1e2872b8637b25a15aa049794472a7ac0cbbd148`. [Sanitized evidence summary](evidence/stability-log-collection-20261210.json).

## Scope and next work

The owner reported performance-row disappearance/recovery and later boost flicker during roughly 7:30–8:05 a.m.; factory speed stayed visible. These new original records are available for offline correlation. No root cause or complete incident-window coverage is claimed by this collection report. Retention, rotation, coalescing, clock alignment and partial trailing records still require analysis.

Keep performance-row handoffs/worker exits separate from pressure-pair freshness and request/reply failures. Preserve original inputs and use the existing analysis tools on copies. Ramp remains held. No further vehicle session is authorized by this report.

[Private recovery verification](evidence/stability-log-collection-recovery-20261210.json) confirms the owner-only Drive archive, complete download SHA-256, all303 member identities and the incremental Git bundle. Raw vehicle files remain outside Git.
