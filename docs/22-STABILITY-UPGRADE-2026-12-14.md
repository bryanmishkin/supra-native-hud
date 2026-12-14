# 2.2 stabilization candidate — 14 December 2026

**The worker-only correction is built and qualified offline, with exact public
2.2 rollback. Installed 2.2, the car, settings and permanent startup are unchanged.**
The next authorized car session saves logs and surviving crash records first,
then performs staged target checks, the correction and one normal owner restart.
The dual-display trial remains suspended; this is not a repair for its unexplained
iDrive reboots.

Branch: `fix/22-frame-stability-20261214`, isolated from public tag `v2.2.0`
(`b08d6790df767f5eedc36ea5464c42c1e6f2ceb9`). Its production worker/feed/resident
source matches installed compiled source `e04b746409422de748e760219607b7271c5044c9`
before these edits. This intentionally excludes the dual trial, Horizontal,
new menu changes and experimental telemetry clients. Other worktrees remain intact.
Candidate mapping: **2.2.1-candidate / internal 2.4.6-frame-stability**; not released.

[Selected exact package](NEXT-DEPLOYMENT.json) · [Next-car handoff](NEXT-22-STABILITY-UPGRADE-2026-12-14.md)
· [Machine-readable results](evidence/22-stability-upgrade-20261214.json)
· [Prior vehicle-log analysis](DUAL-CRASH-AND-22-STABILITY-2026-12-14.md).

## Changes and evidence

Seven retained 2.2 `RPM stale` exits had a fresh cache, 0–21 ms old, while the
frame being processed was 322–479 ms old. The earlier investigation reproduced
one avoidable case: a delayed inactive-bitmap presence query ages an unsent frame
even while new RPM arrives. After that exact validated query, the correction
rebuilds an older unsent frame using a genuinely newer valid sample and its
original receipt timestamp. It sends no extra RPM request, keeps the 10 ms
minimum request cadence, and does not extend the 300 ms freshness limit.
Post-upload/selection delay and genuine source loss still withdraw.

Calls that complete validly but take at least 100 ms now record method, sequence,
timing and byte progress. Stages distinguish presence-before-upload, upload,
presence-after-upload, selection and removal. These records use the existing
bounded journals; no per-frame sync or new polling thread is added.

Native receiver qualification exposed a second, specific cleanup defect. A
successful removal ACK was followed by a correct absent-resource reply that
arrived after the ordinary deadline. The old code threw the recovered-read outcome
before clearing resource ownership. Cleanup then removed that already-removed
bitmap again; the native receiver rejected the duplicate and cleanup failed.
The first attempt and its failed body-delay run are retained privately.

The correction records which removal has a successful ACK and carries the
validated late presence result with the recovery outcome. Ownership is released
only when that same resource is explicitly confirmed absent. Cleanup removes the
remaining owned bitmap once. Lost, wrong-sequence, malformed, missing and uncertain
write outcomes still cannot establish ownership release. No write retry, reply
guessing, timeout increase or permissive receiver change was introduced.

This cleanup defect was reproduced offline. It is not established as the cause
of any historical field event or either iDrive reboot. Original receiver inputs
were unchanged throughout qualification.

## Completed validation

| Check | Result and scope |
| --- | --- |
| Frame interleavings | Eight passed: normal, delayed precheck, post-upload delay, selection delay, source loss, late removal, STOP and factory yield during late removal |
| Actual worker read parser | 14 passed; strict malformed/lost reply and uncertain-write controls retained |
| Worker display recovery | Six passed; STOP/factory handoff and lost/malformed/ambiguous outcomes |
| Actual host worker + unchanged host supervisor | Four passed; late removal restarts a second worker after 283 ms from the exit snapshot, factory takeover delays restart, STOP prevents restart, uncertain cleanup remains quarantined |
| Original paired 008 receiver | Four runs passed: late header, late body, steady and flash; 11/7/17/42 distinct complete 230×36 frame matches; both complete display images restored byte-exactly after every run |
| Fast RPM and shift timing | 44 crossings, no misses or first-OFF frames; maximum modeled crossing-to-selection 20.009 ms, maximum receipt-to-selection 17.482 ms |
| Actual package transactions on host files | 38 interrupted upgrade/rollback cases, 27 protected files, unknown identity/fault refusals, all eight later owner changes preserved on rollback |
| Collector/settings/startup/cache unit tests | 45 passed, including 11 restart-collector and 16 HUD-collector checks |

The receiver executes original code with explicit host telemetry, diagnostic,
ignition and admission fixtures. This is not a complete head-unit startup/service
emulator. Timing omits upstream ECU acquisition and physical scanout. Host
transaction tests model process health, mount state and runtime-library identity;
they do not establish QNX power-loss behavior. None of these checks proves road
endurance or explains the full-system reboots.

## Target artifact and preservation

Only the worker was rebuilt in the retained isolated QNX 6.5 SDK container, with
network disabled, GCC 4.4.2, `gcc_ntoarmv7le_gpp`, C++98 and the released 10 ms
FAST/diagnostic feature flags. No dual-display or Horizontal flag is enabled.

| Component | SHA-256 |
| --- | --- |
| Candidate worker, 389,343 bytes | `c800d660d5fb695ebfd4f0784e61d9b6ba909359a1310b689464af34e410a9eb` |
| Exact 2.2 rollback worker | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` |
| Unchanged supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` |

Static audit passes ARM32 little-endian ELF, `/usr/lib/ldqnx.so.2`, retained
dependency names and strong imported symbols. Dependencies are `libsocket.so.3`,
`libstdc++.so.6`, `libm.so.2` and `libc.so.3`; dynamic factory-service loading still
requires the staged native check. This artifact has not executed on the car.

Private local kit: `outputs/22-stability-upgrade-20261214/upgrade-kit-final.zip`.
Every ZIP member was compared with its original and manifest. The earlier
`upgrade-kit` without `-final` is superseded failed-test evidence, not the selected
package. `NEXT-DEPLOYMENT.json` pins the final ZIP and manifest.

The exact baseline gate refuses unexpected bytes. The unchanged supervisor is
skipped, preserving its bytes, inode and modification time in the rehearsal.
The handoff, My Vehicle menu, profile and startup files are preserved. All eight
preference contents or absences are captured freshly during the actual transaction;
the retained owner snapshot is only a test input. Normal completion uses
`activate`, preserving permanent `enabled`; no one-boot trial is used. Rollback
restores exact 2.2 while preserving supported later owner choices.

## Logs first and remaining car work

The packaged `collect_restart_evidence.py` defaults to an offline plan and uses
only the existing verified connection when explicitly executed. HUD journals,
all 16 trip slots/rotations, faults, identities and eight preferences precede
system context, core counter and bounded regular crash-file copies. It inventories
both the retained dumper path `/var/dump` and `/fs/sda1/dump`, plus the retained
early/normal persistence directories. Symlinks and special files are refused;
watchdog/process-problem devices are never opened.

Missing paths, unsupported listings, partial/growing files, timeouts and storage
limits remain explicit in saved original outputs and hashes. The default crash
phase is capped at 120 seconds, 32 MiB/file and 128 MiB total copied file bytes,
with a local free-space reserve. This is a ceiling, not a waiting requirement or
promise of complete logs. No target log is cleared or consumed. Installation does
not follow automatically: inspect and preserve the completed collection first.

The next separate authorization is for that collection, exact staged loader/
self-checks, clean worker swap with settings/permanent enable readback, and one
normal owner restart with short machine/visual verification. No five-minute trial,
firmware operation, new recorder, startup edit or dual-display run is required.

Private evidence includes failed attempts, original receiver screenshots, raw
fixture traces, compilation commands/audits, timing and transaction results.
Original firmware, profiles, configuration originals, runtime/SDK files and
credentials remain outside public Git. The verified private recovery receipt is
added after upload and downloaded readback.

## Verified private recovery

Engineering commit `f57912ed6e88bbac0f097bef57c4136b29d361f9` is pushed.
The M30 archive's downloaded SHA-256 is
`6368288f49a0f94e5223e6a9efffe680410379b3317bdac8593d8b170c5f06cf`.
All 818 entries and nested archive/source contents were checked. The cumulative
index contains 30 archives and 31,520 entries; its downloaded bytes also match.

[Private evidence and permitted package members](https://drive.google.com/file/d/1DGL7DWzp7_CTvguzJl864RXbgcNYNRoM/view)
· [Private cumulative artifact index](https://drive.google.com/file/d/16b1wbaI5NZckKuAvd8Jvi_A5KiblKReg/view)
· [Verification receipt](evidence/22-stability-private-recovery-20261214.json).

The complete installation/rollback ZIP is verified and retained locally. Private
Drive contains its permitted members and exact hashes of omitted original
profile/configuration and licensed support files. It is an evidence archive,
not a replacement standalone install ZIP. Original inputs and licensed SDK remain
local; M28/M29 retain the original vehicle evidence and preceding analysis.
