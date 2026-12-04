# V2 full-install preparation — 3 December 2026

4 December follow-up: [immediate-ON flashing shift phase](HUD-EXTERNAL-DASHBOARD-2026-12-04.md#v2-shift-light-refinement) passes host tests and a separately built/audited QNX worker. That newer worker is not installed or inserted into this versioned kit. Preserve this release identity; any future kit refresh must repackage and reverify its exact worker.

Saved: [verified GitHub and private Drive recovery](V2-INSTALL-BACKUP-2026-12-03.md).

The continuous 230×36 V2 upgrade is packaged for a controlled parked installation and acceptance session. It has not been installed. The car was not contacted; installed V1, receiver firmware, the V3 early-capture kit and separate V4 work are unchanged. This release does not supply the unresolved full 408×132 V3 path.

Use the [standalone kit instructions](V2-INSTALL-KIT-README.md) and [persistent upgrade contract](V2-PERSISTENT-UPGRADE.md). The private release is `outputs/v2-install-ready-2026-12-03/release`, relative to the outer workspace. All 15 repaired-V1 rollback/identity files are pinned. Only the resident and worker are replacement targets; startup configuration, wrappers, hook and profile retain their existing bytes.

## Installation changes

The worker previously applied a reference Vehicle gear enum whenever a nonzero value arrived. Actual manual-car numbering had not been demonstrated. It now leaves gear unavailable regardless of raw value, retaining raw validity and sample timestamps in the journal. Reference-map unit fixtures require an explicit validation argument. No production setting enables that map. This corrects an assumption; it does not establish a new native gear source.

The controller now performs a read-only health preflight before staging writes: exact current-V1 hashes and enabled token, no inhibit/unconsumed arm, active nonquarantined worker, acknowledged factory idle, fresh advancing RPM/heartbeat and stable worker/boot identity across the check. Explicit `verify-v1` and `verify-v2` phases reuse it after normal owner restarts. Results deliberately report visual/restart verification false; those require separate observations.

The package builder includes the controller, its two standard-library dependencies, baseline contracts, standalone installation/recovery instructions and `SHA256SUMS`. Default invocation prints an offline plan. A verified SSH master and explicit `--execute` remain mandatory for target operations. No target operation was executed here. The copied kit ran its default plan outside the checkout; all 25 listed file hashes passed, and altered replacement and rollback files were rejected. Retained V1 acceptance output was checked for the fields used by the new preflight.

## New verification evidence

| Check | Observed result | Scope |
|---|---|---|
| Upgrade/rollback |24 tests passed, including interrupted swaps, unknown-byte/fault preservation, health races and read-only preflight rejection |Host backend fixtures; no physical power-cut claim |
| Gear and factory feed |Both C++ tests passed address/undefined-behavior sanitizers |Nonzero raw input stays unavailable by default; explicit reference fixture parses |
| Combined worker |12 cases passed: pressure pairs, positive/vacuum, timeout, partial/slow replies, recovery, signal, factory yield, gear expiry, RPM ramp and preference |Actual host worker, loopback peers and factory acquisition fixtures |
| Continuous supervisor |Six radio/navigation handoff-return cycles, seven workers, pending-idle denial and final cleanup; uncertain cleanup quarantined |Actual host resident/worker with modeled peers |
| Pressure endurance |60.498 seconds, 60 checks, no worker restart; observed peak logs 358,422/106,373 bytes |Bounded pressure-loss/recovery host run |
| Pressure lifetime |Three sanitizer-tested start/rotate/stop cycles with bounded logging and idempotent shutdown |Production asynchronous component on host |
| Paired receiver008 |346 acknowledged transactions; both shift modes; 49 samples each, 100 ms median/200 ms maximum gap |Actual host worker through external byte-preserving relay; telemetry/monitor fixtures |
| Paired cleanup |Six HUD/cluster comparisons: zero differing pixels; isolated HP/TQ expiry 408 pixels; flash changes 98 pixels |Emulator output, not QNX worker execution |
| Input preservation |Seven isolated receiver-image hashes unchanged |Original installed firmware untouched |

Private evidence: `lifecycle.log`, `combined.log`, `upgrade-tests.log`, sanitizer outputs, `receiver/worker-analysis.json`, raw request/response records and captured frames. The paired run uses a separately copied runtime selected with `--emulator-work`; the shared runtime is preserved. Prior 40-cycle/three-minute evidence in [the 2 December report](V2-HARDENING-2026-12-02.md) remains historical, not a fresh test of this worker.

## Exact artifacts

| Artifact | SHA256 |
|---|---|
| V2 resident |`c6390cdb09e870832fe00ef7c23053644d1d420400286c12941849350e8eac1e` |
| V2 worker |`cb545ed02d02541bd919c16635b4a82d675b79fedec4589d1de22d8eed0b6803` |
| Repaired V1 resident |`78d463e60e399c299aaf38d608d3fd64593c0863cfd7ea88492eba730bc4e0c3` |
| V1 worker |`5be8a000f7d8d0561a3c7b1d2043d1be5bce88af5d68cbc66c7be5189f232274` |

Built with the retained licensed QNX 6.5 SDK: qcc 4.4.2, `gcc_ntoarmv7le_gpp`, GNU C++98, O2, warnings as errors. Isolated Docker image: `sha256:52937f3b16f779f85eb89365663979906cb0c8cbe2958c391c35455feb2ab5fb`. The build had no network; its container was removed afterward without changing unrelated workloads.

Both are 32-bit little-endian ARM ET_EXEC, flags `0x5000002`, interpreter `/usr/lib/ldqnx.so.2`. ABI/ARM attributes match the exact retained current-V1 executables. Versioned dependency/import checks against captured target libraries pass with zero unresolved strong imports. The resident is byte-identical to the earlier V2 resident; the worker changes for gear gating. Source hashes, build commands/logs, ELF reports and full audits are retained privately. These checks do not prove target execution or current installed-library identity.

## Manual-car mapping

Correlate original raw Vehicle05/00 property228 values and timestamps with independently marked gear selection. Start parked: neutral, reverse and each forward gear that engages normally with clutch depressed, return to neutral, repeat in another order. Require fresh, reproducible distinctions and withdrawal on stale/missing input. Existing parked raw0 is inconclusive, not neutral or an inferred number.

If the signal stays0 at rest, a stationary test cannot qualify it. A separately arranged recorded drive would need independently known gear labels and no driver laptop interaction. RPM/speed can corroborate those labels but cannot supply the only ground truth. If the signal never distinguishes gears, this source is unsuitable. Keep the display unavailable until a separately prepared mapped build is justified. The emulator establishes decoder/display behavior only.

## Remaining vehicle acceptance

Fresh read-only V1 health comes first: the second restoration after the last radio trial was not independently verified. Then stage, clean stop, inhibit/switch, one-boot arm and normal owner restart. Require visible startup, radio and navigation yield/automatic return, five uninterrupted minutes after both returns, machine health and owner visual acceptance before persistent commit. Another normal restart plus `verify-v2`, with separately recorded restart/visual observations, supplies the next persistence check. Exact repaired-V1 rollback is prepared and tested under host interruption fixtures.

Gear remains unavailable. HP/TQ are factory sport values, not dynamometer measurements. Moving pressure was previously observed on-car; boost calibration and sustained cable-free availability are separate checks. Steady/flash preference is file-backed; the native iDrive settings page is excluded. Repeated cold starts and extended-drive endurance remain open. This is a concrete installation candidate, not completed persistent vehicle acceptance.
