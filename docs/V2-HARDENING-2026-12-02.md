# Offline V2 quality hardening — 2 December

This pass changes the upgrade controller and its tests. The QNX resident/worker binaries, renderer, installed V1 and receiver firmware are unchanged. The earlier receiver008 proof remains applicable to those identical binaries; it was not rerun merely for installer edits.

## Defects reproduced and corrected

Four new tests failed against the previous upgrade controller:

- A worker restart during the heartbeat-check wait could still allow commit using the earlier acceptance snapshot.
- A fault marker created during that wait could still allow an enable token to be written. The gate would honor the fault marker, but permanent acceptance should not have succeeded.
- A pre-existing, truncated saved activation token was not validated before the live token was removed.
- A newly saved activation token was not synced before removal of the live token.

Commit now validates the pinned stage, checks acceptance before and after the wait, and requires fresh, advancing RPM samples and an advancing supervisor heartbeat. It checks the same boot observation and worker-start count again before enabling. This is not a distributed atomic lock against events occurring after the final check; the existing disabled-marker precedence remains the final startup guard.

Activation backup bytes must match exactly and are synced before the original token is removed. Unknown or incomplete backups stop the switch while inhibition stays in place. Fault records are never erased by this workflow.

## Verification

Nineteen upgrade tests pass, covering the reproduced defects, operation-boundary interruption/rollback, staged/installed corruption, unavailable and stalled RPM, in-flight partial journal lines and bounded cross-file timestamp skew, shift preference updates, and a real local shell backend test for exclusive writes, quoting, modes and replacement. The local shell test is not a QNX filesystem/power-loss simulation. Operation-boundary fault injection does not prove physical storage durability under arbitrary power failure.

The production `AsyncBoost` implementation passes three start/rotate/stop lifecycles under AddressSanitizer and UndefinedBehaviorSanitizer. A synthetic acquisition boundary writes larger log records to exercise the real 1 MiB rotation quickly. Samples advance, the log stays within the threshold plus one record, shutdown finishes within 500 ms, and repeated shutdown is harmless. This proves that code path, not live DME timing.

The extended resident integration uses actual host-built V2 resident/worker binaries with synthetic input and loopback display peers. It alternates radio/navigation takeover, verifies CLEAN precedes factory sends, withholds idle ACKs to check admission, and exercises repeated pressure loss/recovery while checking heartbeat, samples, log bounds and worker identity. It separately tests uncertain-removal quarantine.

Initial stress attempts are retained as failures: the first used an overly specific once-per-second heartbeat-change assertion; the second incorrectly compared Python's default monotonic clock against C++ CLOCK_MONOTONIC on macOS. The latter produced a negative 126-million-ms age, revealing the test-clock mismatch. Failure-log collection also attempted to copy sockets. The harness now uses `clock_gettime(CLOCK_MONOTONIC)` and copies only files/directories. Production timing thresholds were not relaxed.

## Final stress result

The corrected run passed 40 alternating takeover/return cycles (41 worker starts), followed by 180.43 seconds of pressure loss/recovery with zero additional worker restarts and 179 health observations. Peak observed drawing/pressure journal sizes were 1,003,542 and 317,985 bytes. Pending idle ACKs blocked drawing, RPM continued through pressure failures, final cleanup passed, and the separate uncertain-removal case quarantined. Evidence is in `outputs/v2-hardening-2026-12-02/stress.json`.

This is a short offline stress result, not hours of endurance or actual QNX/car execution. The dedicated sanitizer test exercises pressure-log rotation beyond what this soak reached.

## Reproduce

Run from the repository root with the private profile:

```sh
SUPRA_TEST_CYCLES=40 SUPRA_TEST_SOAK=180 \
  sh environment/test-v2-resident-offline.sh /private/supra-profile.bin /private/new-hardening-output
```

On a laptop, prevent idle system sleep for the duration of this command; deliberate suspension is a separate failure/recovery scenario. The integration parameters are bounded to 1–1,000 cycles and 0–3,600 seconds. A failed stress run preserves available state and release files beside its output.

The upgrade remains a parked installation candidate. Follow [the exact upgrade and rollback procedure](V2-PERSISTENT-UPGRADE.md); current on-car startup/return/endurance acceptance, manual-car gear mapping and native settings-page loading are not established by this pass.
