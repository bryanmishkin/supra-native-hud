**21 December dual qualification passed:** two fresh serial boots completed 110 states, 6,290 posts, four 90-second holds and two actual 120-second guards, with exact restoration of both displays and no native reset/capture failure. The package rehearsal passed 110 interruption cases and 15 refusals. The new receipt permits only a bounded stationary trial; physical routing, whole-HU reboot cause and permanent installation remain unqualified. Installed HUD unchanged. [Current trial handoff](docs/DUAL-QUALIFICATION-2026-12-21.md).

**19 December dual startup correction:** native GPIO ownership identifies request pin1.0, while the inherited emulator recipe used1.4. The isolated correction reached native readiness and visible dashboards in three untraced boots. Full qualification is still incomplete: host sleep and a simulated-source scheduling gap interrupted the tests. The source publisher is now isolated and tested; the Mac must remain awake for two complete fresh runs. **Car trial remains disabled; installed HUD unchanged.** [Current evidence and continuation](docs/DUAL-STARTUP-2026-12-19.md).

**16 December dual recovery integration:** supervisor fix, producer-exit-gated cleanup and persistent trial evidence are implemented on `fix/dual-recovery-integration-20261216`. QNX recovery/guard, host regressions and one complete 55-state receiver run passed. Two fresh boots then failed factory initialization before the app launched. **Car trial remains blocked; review package cannot activate without a new repeated-run receipt.** [Evidence and handoff](docs/DUAL-RECOVERY-TRIAL-2026-12-16.md). Installed 2.4.6-frame-stability is unchanged; do not reuse old dual trial receipts.

# Agent entry point

**16 December offline correction:** read
[crash/power findings](docs/STABILITY-POWER-FINDINGS-2026-12-16.md) and
[prepared recovery-record handoff](docs/NEXT-RECOVERY-RECORDS-2026-12-16.md).
Branch `fix/power-stability-20261216` contains a new pair, internal
2.4.6-recovery-records, built/audited and host-tested only. Installed
2.4.6-frame-stability remains unchanged. The dual supervisor core corroborates
an abort in reaping/stream initialization; whole-HU reboot cause and battery
sleep remain unproved. Do not call optional-demand reduction send isolation or
a sleep fix. Do not deploy/reconnect without new authorization.

**16 December installed correction: internal 2.4.6-frame-stability.** Read
[APP-STATUS](APP-STATUS.md), [installation evidence](docs/FRAME-STABILITY-INSTALLED-2026-12-16.md)
and [battery review](docs/BATTERY-SHUTDOWN-REVIEW-2026-12-15.md). Native checks and
one normal owner restart passed; worker 1 was healthy. All eight settings,
permanent startup, original supervisor/menu and firmware are preserved. Connections
are closed and the owner is back inside. Current work is offline analysis and
supported stability/shutdown fixes using the fresh logs, watchdog records and cores.

The `fix/22-frame-stability-20261214` worktree contains the installed correction.
The public label 2.2.1-candidate remains unpublished; public 2.2.0 is exact rollback.
`upgrade-kit-final` is a completed transaction/rollback record, not an upgrade to
rerun against the new baseline. Preserve its bytes and the separate V4/feed work.
Do not rearm the failed dual trial or claim this correction fixes battery sleep or
the unexplained iDrive reboots. No new vehicle action is authorized now.

## Current identities and scope

- The installed pair is supervisor `6f7b5ee…`, worker `c800d66…`; organized My Vehicle menu `fecc518…` / XML `575e4ee…`; handoff hook `e8190ab…`. Full hashes are in current status and the release manifest. Worker correction source is `f57912ed6e88bbac0f097bef57c4136b29d361f9`; preserved supervisor source is `e04b746409422de748e760219607b7271c5044c9`; menu source is `95d0267a17299fc936ae07e3e0569d4c76bd9d0a`. No publication rebuild or reinstall.
- Use tag `v2.2.0` and its per-component provenance for the release. `v2-ux` is active engineering; `main` is maintained landing documentation over historical source. Do not merge unrelated research to update the page. V4 has its own branch and owner.
- Preserve newer commits, unpublished `tools/v22_settings_ux/`, menu research, separate factory-feed/V4 work, originals and private rollback. Inspect HEAD, status and worktrees first.
- The 2.4.5→2.4.6 kit is now a completed transaction and exact rollback record. Do not redeploy it against 2.4.6 or feed public 2.1.1 into its exact-baseline checks. Existing candidate labels in historical contracts are intentional. [Upgrade requirements](docs/UPGRADE-2.2.md).
- Keep the four-entry My Vehicle root, explicit view scopes, page-focus ownership and style6 gear scheduler. Brightness applies only to four minimal modes. Full-dashboard field preferences survive view changes. Shift cue alone is intentionally dark below threshold.
- Fresh-cache and late-read recovery are installed; a lost/malformed reply or ambiguous write is not proven recoverable. Retain original timestamps, stale shift suppression, factory priority and exact owned-resource cleanup. The 16 December check saw worker 1 healthy; do not claim uninterrupted or proven road endurance.
- Keep the fast RPM path and first-on flash behavior. Separate schedules do not prove optional send isolation. Factory notification research is not in the released binaries. Do not merge an unqualified replacement feed as a documentation change.
- Public 2.1.1 is historical. Faulty 2.1.0/2.0.x compiled releases remain withdrawn; retain immutable source and private recovery. Do not require installing a withdrawn intermediate.
- V3, early-start capture and runtime-loader investigations remain separate/paused. The modified full-area emulator is not a deployable stock interface.

[Installed evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-INSTALLED-2026-12-11.md) · [Fixes and limits](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md) · [Prior chronological entry point](https://github.com/bryanmishkin/supra-native-hud/blob/1a7707fa36b90d7a52a532339833eb4f9ad8e7ad/AGENTS.md).

For authorized connection work, use the documented current Ethernet/route checks and distinguish the diagnostic gateway from the SSH endpoint. Navigation guidance is not SSH enablement. Save logs before restarting; a healthy HUD is not a prerequisite to preserving its fault evidence.

## Scope and authority

Work offline unless the current user request authorizes vehicle access. No inferred permission to connect, deploy, change startup/coding/firmware, restart services, force reconnects or clear fault state. Prior session permission does not create an ongoing unattended vehicle session. User instructions determine scope and override historical task suggestions.

Keep factory firmware, profiles, configuration originals, libraries, SDK/license material, raw captures, vehicle identifiers and credentials outside public Git and release assets. Commit sanitized code/reports and exact evidence identities. Retain failed attempts. Use the existing private recovery workflow with manifest verification and downloaded readback; do not publish private links as publicly downloadable evidence.

## Preserve the installed system

Use exact baseline/candidate/menu/runtime checks and the established transaction controllers. [Normal upgrades](docs/UPGRADE-2.2.md) preserve permanent `enabled` throughout the swap and use an owned `disabled` marker for incomplete work. Normal completion is `activate`, not a one-boot `arm` followed by a forgotten commit. Trials require explicit selection.

Do not bypass unknown hashes, pending faults or uncertain cleanup. Restore the exact menu before the HUD pair on combined rollback. Do not delete unrelated files, kill supervised factory processes, reset Docker, prune SDK storage or disrupt V4 jobs as an implicit repair. Copy surviving logs before a restart or new diagnostic work when collection is authorized.

## Engineering and evidence

- Reuse the existing factory lease/transport, asynchronous diagnostic owner, preferences and recovery. Do not create a competing production diagnostic connection for gear.
- Run paired receiver experiments serially. Use disposable emulator application copies for modifications and preserve input hashes. Record every changed region; label stock and modified execution separately.
- Inspect actual current tool source and `--help` before documenting commands. Build only relevant artifacts in the retained licensed SDK; never treat compilation/import checks as target execution.
- Prefer focused tests for changed behavior: complete-frame comparisons, stale input, factory handoff, ownership/cleanup, failure recovery and restart persistence as applicable. Do not repeat old experiments without new evidence.
- An ACK is not a rendered frame; decoded pixels are not consumer binding; an internal function pointer is not a registered external interface. Distinguish native execution from modeled callbacks and emulator results from car observations.
- Keep claims bounded. V3's working externally fed 408×132 adapter changes the emulated receiver application. It is not a stock API, supported RAM loader or deployable package. Reviewed failed routes do not prove universal impossibility.

## Completion

Update the current status when facts change, add a dated report for new evidence, and use the [development guide](docs/HUD-DEVELOPMENT-GUIDE.md) and V3 path register to avoid redundant investigation. Keep user documentation and public/internal version mapping aligned. Commit only intended files, verify the remote commit and preserve private recovery. Do not mark an installation permanent or a display restored without its corresponding evidence.
