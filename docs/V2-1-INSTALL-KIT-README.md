# V2.1 upgrade and next parked trip

Prepared offline, not installed. V2.1 adds boost diagnostic detail and bounded retained errors. It keeps the accepted 230×36 display, pressure conversions and timing, factory priority, recovery and shift behavior. Gear remains unavailable until the separate manual signal is verified.

## Order for the next trip

1. Establish the existing verified connection and confirm V2 is visible/updating with both displays normal. Read-only preflight checks the exact installed V2 and all 15 preserved baseline files.
2. Run the separate **manual MOST capture kit before upgrading**. Its checks deliberately pin installed V2, not V2.1. It requests a 15-second passive observation with a 512 KiB combined output ceiling. Follow its usage-only loading check, foreground capture, evidence retrieval and exact-owned cleanup. It neither restarts MOST nor changes startup. A midstream result cannot establish the complete startup registry. Unknown completion means retain evidence and do not retry or delete.
3. If separately authorized during the parked session, use the existing raw gear-program probe to compare the cluster's stationary selections with registered C0/D09 replies and the known 05/228 control. No inferred gear is installed. No movement is required for this observation.
4. Upgrade V2 to V2.1 using the transaction below. Allow the existing five-minute acceptance window; short captures are not endurance validation.

## Portable transaction

The kit's `v1/` directory is the transaction's **rollback slot containing installed V2.0**; `v2/` contains **V2.1**. These slot names preserve the tested transaction implementation. `manifest.json` explicitly labels both versions and pins the installed V2 hashes independently of the kit. Original V1 rollback remains in the preserved prior release, outside this transaction.

From this kit, the following prints a plan without opening a connection:

```sh
python3 tools/v2_upgrade.py preflight --kit .
```

During a separately authorized car session, each phase uses `--execute --kit . --output /new/local/evidence --ssh-socket /current/verified/socket`. The controller requires an existing SSH master and never reboots or reconnects automatically. Use a fresh evidence directory for this transaction; keep subsequent phase outputs together there.

| Phase | Requirement / result |
|---|---|
| `preflight` | Read-only baseline hashes, activation/fault state and advancing heartbeat/RPM |
| `stage` | Verified old/new pairs and sync helper; V2 remains running |
| `freeze` | Cooperative stop, terminal cleanup, then owned startup-inhibition marker |
| `switch` | Replace only the resident and worker with V2.1; preserve all 13 other pinned files |
| `arm` | One-boot token; owner then performs the usual normal iDrive restart |
| `observe` | After visual startup and successful radio/navigation yield-return, start the uninterrupted machine observation |
| `collect` | Copy active/previous display and pressure journals, status/stderr and both retained boost-error files |
| `commit --visual-acceptance-complete` | Requires separate visual acceptance, both factory returns and five uninterrupted minutes after `observe` |
| `verify-candidate` | Read-only check after another normal owner restart |

Verify RPM/PSI/HP/TQ update and both displays remain normal. If boost becomes unavailable, keep the original logs before restarting. **There is no need to provoke a high-RPM or loaded-boost event while parked.** A short idle test does not calibrate boost under load.

If the trial fails, preserve evidence. `freeze` obtains a clean stop and this transaction's inhibition marker; `rollback` then restores the exact installed V2 pair and its saved activation. If a fault marker, unknown binary, uncertain cleanup or incomplete stage is present, stop for review instead of bypassing it. After restoration, perform the normal owner restart and `verify-baseline`. Rollback retains diagnostic files; it does not erase evidence or restore startup because startup was not changed.

## Boost evidence

The existing RAM pressure journal records bounded raw replies. New error/recovery records add worker PID, monotonic reader identity, cycle, wall-clock correlation, failed DID, stage, reason, meaningful system errno, response bytes, pending-response count, shared deadline timing, partial-pair state, retry time and last-good sample timestamps. Frame records now include sample timestamps and validity, so software visibility gaps can be correlated without guessing what the driver saw.

The worker retains selected error/recovery events in `/var/opt/supra-hud/v1/boost-errors.jsonl` and `.previous`, each at most 64 KiB. Normal writes are limited to one per second; intervening events coalesce to the newest pending event with a count. Shutdown flushes that pending event once. Oldest history rotates; this is not an unlimited incident recorder. Full per-attempt detail remains in the bounded RAM journal until rotation or worker replacement.

Persistence uses regular-file writes without `sync`/`fsync` in the handoff path. It survives normal worker handoffs/restarts when written, but is **not guaranteed across sudden power loss**. A write failure disables persistent logging for that worker and records the failure in RAM/stderr; it does not turn missing pressure into zero or quarantine the HUD. Filesystem stalls are not given a new hard real-time guarantee.

Analyze copied JSONL files offline with:

```sh
python3 tools/summarize_boost_diagnostics.py /copied/boost-errors.jsonl /copied/active.jsonl.pressure.jsonl --output /new/boost-summary.json
```

The analyzer preserves source hashes, counts partial/bad lines and deduplicates the same event copied from RAM and retained storage. It does not infer the missing cause of old V2 failures.

## Remaining target checks

Compilation, static ABI/import checks and host process tests are separate from head-unit execution. The next session still needs fresh installed-file identity, native loading, real pressure/factory behavior, persistent-file writes and restart checks. The recorder additionally needs actual current `/tmp` execution, BPF/veom0 access, free space and attributable termination. A recorder compile does not establish any new HUD provider or full-area V3 capability.
