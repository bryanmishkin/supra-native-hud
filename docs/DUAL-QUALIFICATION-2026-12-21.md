# Dual-display repeated qualification — 21 December 2026

**The remaining repeated-emulator gate passed.** Two fresh serial boots completed all three sequences with the existing corrected supervisor, worker and cluster producer. This qualifies preparation of the bounded 120-second stationary trial. It does not qualify permanent installation, physical secondary-display routing, road endurance or a battery-sleep fix. The installed HUD and vehicle remain unchanged.

## Demonstrated result

Both boots used request pin GPIO1.0, the retained request-edge hold/shared-clock model and the independent simulated telemetry publisher. The Mac stayed awake under a process-owned idle-sleep assertion; no power preferences changed. No receiver application patch, debugger or forced native callback was used. Prepared kernel/peripheral accommodations, host Screen forwarding, simulated telemetry and factory-broker events remain explicit fixtures, as in the [integration report](DUAL-RECOVERY-TRIAL-2026-12-16.md).

| Check | First fresh boot | Second fresh boot |
| --- | --- | --- |
| Complete states | 55 | 55 |
| Dashboard posts, three phases | 1,027 / 1,098 / 1,020 | 1,026 / 1,099 / 1,020 |
| Sustained holds | 90.093 s / 90.012 s | 90.035 s / 90.058 s |
| Actual host normal-boot guard completion | 120.060 s | 120.111 s |
| Largest simulated-source publication gap | 117 ms | 109 ms |
| Native reset / capture-start failures | 0 / 0 | 0 / 0 |
| Complete HUD and cluster restoration | Exact after every phase | Exact after every phase |

The unchanged independent validator admitted both runs, their exact host binaries, original-input preservation, all source generations, continuous visible progress, clean guard ownership and identical emulator configuration. Total: 110 states and 6,290 posts. Both guards report clean child exit, no forced termination, consumed one-shot request and unchanged permanent enable. All experiment-owned processes closed.

The 100 ms simulated source and posted-frame counts are test-fixture measurements, not physical RPM acquisition rate, optical latency or a proven display refresh rate. No production RPM cadence, freshness limit, first-on shift behavior, diagnostic ownership or target binary was changed in this turn. Existing fast-path evidence remains bounded to its documented fixtures.

## Available behavior and limits

- Mirror retains the current presentation. Independent adds the separate 460×237 cluster dashboard through the qualified receiver consumer while preserving the performance HUD. The compact HUD strip remains mirrored in the cluster.
- Performance, Health and four-field Custom dashboards, saved cluster settings and native menu integration are retained. This turn repeats the combined rendering/lifecycle tests; it does not claim a new physical-menu validation.
- HUD On with cluster Factory Only remains unsupported. Do not offer it as a working separation mode or change coding to obtain it.
- The earlier physical iDrive restart cause remains unproven. The integrated supervisor correction and producer-exit-gated resource release have offline evidence; this is not a claim that every physical restart is fixed.
- Factory handoff controls passed in the disclosed harness. All physical warnings, optical timing, natural vehicle sleep and road endurance remain unqualified.

![Fresh receiver-emulator independent cluster dashboard; simulated values](images/dual-qualification-20261221/independent-cluster.png)

![Simultaneous receiver-emulator HUD; simulated values](images/dual-qualification-20261221/independent-hud.png)

## Exact package and recovery contract

Use only the new package containing this report and the two-run `stationary-qualification.json`. Its manifest must have `stationary_trial_ready=true` and `installation_ready=false`. The prior disabled review kit and the suspended December 14 package are not substitutes. Permanent activation remains refused; this is a one-shot trial with a 120-second limit and eight-second exit grace.

The exact installed baseline is internal `2.4.6-frame-stability`, not a generic public 2.2 package. Candidate runtime remains the already-built `dual-recovery-20261216` pair and helper. Exact rollback includes the installed runtime and organized My Vehicle menu. Existing eight HUD settings, cluster preference bytes and permanent startup must be preserved. No firmware, factory startup configuration or installed component changes occur offline.

Package generation verified every component and passed all 13 offline controller phases. The exact package's bounded-trial rehearsal passed 110 interrupted upgrade/rollback cases and 15 refusal controls, preserving preferences and permanent enable. Five qualification-admission tests also passed. Stop, health and mount boundaries are modeled; a host rehearsal is not an installation.

The initial rehearsal invocation used the package itself as the complete baseline and stopped before a transaction because the unchanged hook was not bundled in its runtime-only rollback directory. That failed attempt is retained. The corrected rehearsal used the retained December 16 complete baseline, verifying all 15 file identities before copying any fixture inputs. No identity check was removed and no target component changed.

## Next authorized parked session

1. Pull surviving HUD, trip and system crash logs first. Compare actual installed hashes, settings, permanent-enable bytes, retained trial evidence and available storage with this package. Refuse an unexpected baseline or unreviewed old trial state.
2. Run the existing read-only loader/Screen checks. Save exact rollback and establish owned cleanup before swapping our components. No factory service restart or firmware operation is part of the procedure.
3. Stage the exact pair, helper and menu; verify preferences and permanent enable. Read the saved cluster mode and establish Mirror explicitly with the owner's approval, preserving its original value. Arm only the bounded normal-boot trial.
4. One owner-controlled normal iDrive restart. Keep Mirror until monitoring is ready, then select Independent. Confirm a distinct cluster dashboard and normal factory instruments. Capture the persistent guard, supervisor, worker and producer evidence; do not depend on reconnecting SSH before the short trial ends.
5. At expiry, verify owned cleanup and both factory displays. Retrieve the complete trial evidence before any further restart. A missing or unclean result is unknown cleanup and does not authorize automatic rollback or another trial.
6. Restore the original menu before the exact installed runtime, verify settings and permanent-enable bytes, and confirm a normal restoration restart. This candidate is not left installed permanently after the trial.

No vehicle session is authorized by offline qualification. The next useful engineering step after the package rehearsal is the monitored physical trial; another equivalent emulator repeat is not required without new changes or evidence.

## Reproduction and evidence

Execution source checkpoint: `41dc3b4f4e3a4055e5f12f5890f4130acb2fcdff` on `fix/dual-recovery-integration-20261216`. Exact target artifacts retain the December 16 build provenance. New local evidence: `outputs/dual-qualification-20261221/run-01`, `run-02`, their original commands and the closed two-run qualification receipt. The existing `qualify_restart.py` ran serially with `--request-pin 1.0 --fp-clock original --baseline-timeout 120 --ready-edge-policy retained-hold --link-live-from-reset --observe-spi --shared-clock`; both original 90-second holds and the 120-second guard remained unchanged.

[Machine-readable qualification summary](evidence/dual-qualification-20261221.json). Original success/failure evidence from December 16/19 is retained separately; no failure was overwritten. New source, screenshots, process results, original emulator link records and exact package/rollback are archived privately with per-file manifests and downloaded readback. OEM firmware, private profile and licensed SDK inputs remain excluded.

[Verified GitHub/Drive recovery and exact package identities](DUAL-QUALIFICATION-BACKUP-2026-12-21.md).
