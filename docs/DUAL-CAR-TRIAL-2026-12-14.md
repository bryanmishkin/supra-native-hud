# Dual-display vehicle trial and restoration — 14 December 2026

**The candidate is suspended. Independent physical rendering was not demonstrated. Exact public 2.2, its original menu, all eight settings and permanent startup are restored. The owner confirmed the usual HUD and both factory displays normal after one restoration restart; the maintenance connection is closed.**

## What was actually tested

The authorized stationary session used unchanged `upgrade-kit-09` from engineering checkpoint `23fd472`, retaining its original offline evidence and hashes. Logs were collected first: 173 reads, 11,031,733 bytes, 22 absent records and no read failures. The exact installed 2.2 baseline matched. Native worker checks passed. The separate inventory executed on the head unit, found 1280×480 and 800×480 displays and released its private context without creating a window. OTHER2 was initially empty. This did not prove external routing to a physical cluster panel.

The exact candidate/menu were temporarily installed with permanent enable preserved. The first normal boot showed the existing mirrored presentation. The owner selected Independent, saw the custom content disappear and subsequently confirmed an additional automatic iDrive restart. A separately requested repeat showed Mirror and then another automatic restart before any further mode selection. Neither trial established an independent panel.

| Retained observation | First trial | Repeat |
| --- | --- | --- |
| Persistent trip generation | 38 | 39 |
| Last recorded worker exit reason | `cluster_configuration_changed` | `diagnostic_transport:reply stuck` |
| Exit snapshot / newest RPM receipt | 48,200 / 48,198 ms | 59,354 / 59,353 ms |
| Diagnostic evidence | Valid gear replies, then reader stopped for mode change | Valid gear replies, then reply deadline at 56,308 ms; reader stopped at 59,360 ms |
| Full guard completion / transient worker trace | Lost across additional boot | Lost across additional boot |
| Owner observation | Restart after attempting Independent | Restart in Mirror without another action |

These are receipt-clock observations, not optical latency measurements. RPM remained fresh at the recorded exits. The second diagnostic failure is real; its relationship to the head-unit restart is unproven. The repeat means Independent selection cannot be treated as a necessary cause. Do not label either disappearance a successful 120-second automatic shutdown.

## Monitoring and corrected interpretation

The first post-restart read found a consumed trial, empty resident stderr, no worker/helper and both factory gates reporting readiness timeout. Initially this suggested a failed launch. The surviving persistent generation-38 records disproved that interpretation: the worker had run in the preceding boot. The owner confirmed the additional restart, explaining the loss of RAM-based trial records. The fresh boot refused the already-consumed trial before starting another resident.

An isolated target file-sync probe and a one-second native guard rehearsal with an inert child passed. They did not reproduce the application failure. They did not draw, query vehicle telemetry or establish prior-trial cleanup.

A bounded Mac recorder was prepared to save original file snapshots at 2 Hz, with Screen/process snapshots every two seconds. The repeat rebooted before its authenticated connection was available. **No continuous live crash capture was obtained.** Original failed connection attempts, recorder output and persistent journals remain retained. Repeating a test while intending to monitor is not equivalent to collecting the required trace.

## Exact recovery

The original automatic rollback correctly requires a guard completion record. No such record was fabricated, and the old pretrial `STOPPED` file was not accepted as proof that either trial cleaned up.

Recovery used an explicitly reviewed post-reboot state: owner-confirmed head-unit restart, consumed-token refusal in the fresh boot, no resident/worker/helper process, no runtime ownership files and an empty secondary Screen output. It retained both failed attempts and matching markers privately, inhibited only our application's startup, restored the byte-exact original menu, returned its storage to read-only, then restored the byte-exact 2.2 supervisor/worker and removed the exact inactive helper and active trial tokens. Settings and permanent enable were verified. No factory service was killed or restarted by the controller; no firmware, coding or startup configuration was modified.

The user performed the restoration restart and confirmed normal 2.2 and factory displays. This is not a new road-endurance result. Small private incident-review/probe records and the original rollback stage remain for recovery; they do not launch processes.

## Offline work required before another trial

1. Preserve a bounded guard/supervisor trace across a head-unit reboot, including launch, child identity, terminal worker outcome and cleanup phases. Test the actual native startup timing and failure paths; do not rely on SSH becoming available during a short trial.
2. Reproduce the Mirror worker exit/recovery path and mode-change exit under the exact QNX artifacts. Source inspection shows cluster-helper creation is conditional on Independent; do not assume the helper ran in the second trial without evidence.
3. Correlate native restart records or retained crash dumps with these two persistent trip generations. The final directory inventory identified a persistent dump directory and a core counter, but its contents were not retrieved before the restoration restart. The counter alone identifies neither a crashing process nor causation.
4. Requalify the corrected application and reboot-resilient recording together. The old paired-emulator successes remain valid within their disclosed boundaries; they no longer justify repeating this exact physical candidate.

The existing kit is retained for exact recovery and historical reproduction, not another car trial. No full-area HUD or independent physical cluster acceptance was added by this session.

[Sanitized evidence identities](evidence/dual-car-trial-20261214.json)


## Verified private retention

M28 contains 2,996 manifest entries, including the permitted original trial/recovery evidence and exact Git source snapshot at `5ce1dfb9c45d1a3d95840e47f7e6fa9136a0d66e`. The 35,713,467-byte archive was downloaded back; every member size/hash and the nested Git archive matched. Restricted original binaries/libraries and profiles remain local. The cumulative 28-archive/30,317-member index also matches downloaded bytes and marks this candidate suspended.

[Private evidence archive](https://drive.google.com/file/d/1qBC03V9fj2RLNem2wV3gsRgkww-AoTrn/view) · [Private artifact index](https://drive.google.com/file/d/1hzM8mh8CxWDfBjuHTXdHmXuZkvrwmDS_/view) · [Verification receipt](evidence/dual-car-private-recovery-20261214.json). Access remains private.
