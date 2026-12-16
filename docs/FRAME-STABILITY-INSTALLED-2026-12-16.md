# Frame-stability correction installed — 16 December 2026

Internal **2.4.6-frame-stability** is installed and permanently enabled. The owner
confirmed one normal iDrive restart, an updating HUD and normal factory displays.
The post-restart machine check verified advancing RPM receipt timestamps and
heartbeat, worker 1 running, factory availability and no quarantine. All eight
settings, original supervisor, My Vehicle menu and startup configuration were
preserved. Exact public 2.2.0 rollback remains staged and retained locally.

The prepared public label is **2.2.1-candidate**; no public release or tag changed.
The [qualified correction](22-STABILITY-UPGRADE-2026-12-14.md) refreshes stale
unsent artwork after a delayed valid presence query and avoids duplicate removal
after validated late absence confirmation. It adds slow-call evidence without
changing RPM cadence. It is not a battery/sleep fix or a demonstrated fix for the
failed dual-display trial's reboots.

## Logs first

The owner started the engine before collection. The battery warning appeared on
entering the car and disappeared after engine start; exact wording and identifier
are unavailable. No warning or fault history was cleared.

The Mac initially selected Wi-Fi for the car's link-local addresses. The existing
Ethernet-bound connector used the current actual source. A TCP-only bound check to
the known gateway established its Ethernet host route without application commands.
The owner enabled maintenance access. Ordinary SSH used saved credentials and
strict host verification. Initial refusals and the short authentication wait are
retained. The agent did not operate the diagnostic debug-gate unlock or change
network settings.

| Collection | Result |
| --- | --- |
| HUD reads | 173 completed: 159 present, 14 missing-file observations |
| HUD evidence | 10,315,376 stdout bytes; 346 stdout/stderr hashes verified |
| Restart/persistence reads | 357 commands; 114 regular files copied; 2,634,684 file bytes |
| Restart output verification | 714 stdout/stderr hashes verified |
| Collection duration | HUD 9.07 s; restart/persistence 15.63 s |
| Installed baseline | Exact public 2.2.0 identity matched |
| Target changes during collection | None |

Surviving watchdog/Systemload logs and crash files named for `supra-resident-qnx`,
an earlier factory-RPM candidate, `mwud` and `NavNBTEvoController` were recovered.
Some appear through both dump locations; counts are copied paths, not unique
crashes. These files were collected before this installation. Their creation times
and relation to individual incidents require offline analysis. The old worker was
generation 3 and healthy during preflight; its earlier changes need journal review.

## Installation and restart

All 63 package files matched their manifest. The full local kit ZIP remains
`eabf774d90fea31aed27c440dd3ea98465e5c595159a820fecdb3eea3e2e5716`.
The staged new worker passed both native head-unit self-checks, including exact
boost diagnostic-log formatting, without vehicle I/O. The old HUD stopped with
verified cleanup; the owner confirmed the row gone and factory displays normal.

Only the worker changed. Normal `activate` preserved permanent startup; no one-boot
trial was armed. All eight settings matched before activation and after restart.

| Item | Verified result |
| --- | --- |
| New worker | `c800d660d5fb695ebfd4f0784e61d9b6ba909359a1310b689464af34e410a9eb` |
| Exact 2.2 rollback worker | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` |
| Unchanged supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` |
| Post-restart worker | Generation 1, running, available, not quarantined |
| RPM receipt progression | 121769 → 123091 ms |
| Heartbeat progression | 121836 → 123155 ms |
| Visual confirmation | Owner: HUD updating and both factory displays normal |

The restart closed the first maintenance connection. After the owner reopened
access, final read-only checks passed. Both owned SSH control sockets are absent;
the post-restart master exited successfully. This closes our connections, not the
head unit's SSH service. The owner was released to disconnect and subsequently
confirmed being back inside. Further work is offline.

No additional arbitration trial, dual-display retry, five-minute test, electrical
sleep test or road test occurred. Short health and one restart do not prove road
endurance or resolve the battery warning. Firmware and factory startup files were
unchanged. [Exact receipt](evidence/frame-stability-installed-20261216.json).
