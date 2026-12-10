# Agent entry point

Read [current status](APP-STATUS.md), the [HUD development guide](docs/HUD-DEVELOPMENT-GUIDE.md), and the relevant dated evidence before changing anything. This file contains current rules; the old chronological entry-point history is linked in [documentation history](docs/DOCUMENTATION-HISTORY.md).

## Current identity and branches

- Current public **2.1.1 is internal2.4.1 plus handoff-20261209**, the exact installed corrected worker/menu and repaired supervisor/hook. Use `docs/RELEASE-2.1.1-PUBLICATION-2026-12-10.md` and tag `v2.1.1` with its per-component source identities. Prior2.1.0 compiled assets are withdrawn; preserve its source tag and private rollback.
- Public2.0.0/internal2.3 and2.0.1/internal2.3.1 compiled downloads are withdrawn at the owner's request because their boost/gear path depends on diagnostic availability associated with ENET. Preserve their source history and exact private rollback; do not republish those assets or suggest installing a faulty intermediate.
- The reference car has permanent2.1.0 startup, verified after restart with unchanged settings. The owner subsequently confirmed cold start without ENET. This is an owner report, not a captured cold-start trace or a completed road-endurance test. See `docs/FACTORY-METRICS-INSTALLED-2026-12-09.md` and `docs/evidence/factory-metrics-cold-start-20261209.json`. The car is disconnected.
- `v2-ux` holds active HUD engineering. Default `main` has current landing documentation but is not the 2.0 source baseline; use the release tag for reproducible builds. V4 has its own `v4-live-navigation` branch and owner.
- Public2.1 development uses internal `SUPRA_V24`/`SUPRA_V24_SETTINGS`, separate `display-profile-v21` preferences and selected-only standard diagnostics. The initial candidate failed extra-metric vehicle acceptance; the later factory-route worker correction is now installed and released as described above. Read `docs/PUBLIC-2.1-PACKAGE-2026-12-08.md` and its remaining qualification gates; preserve the installed correction, exact private rollback and immutable source tags. See `docs/PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md` before further metric work.
- Inspect current HEAD, status and worktrees before editing. Preserve newer work, `tools/v22_settings_ux/`, menu-placement research, V4, private rollback and original inputs. Never merge unrelated research to update the landing page.

The9December probe and subsequent worker-only correction installation are complete. Read `docs/FACTORY-METRICS-INSTALLED-2026-12-09.md`: installed worker is `bd2fa99...`; previous `0e2cf7d...` remains exact rollback. Do not use the pre-upgrade baseline check against the corrected installation or repeat service discovery. The pinned kit in `docs/NEXT-FACTORY-METRICS-UPGRADE.md` remains the transaction/recovery record, not a pending installation.

Ramp stays on hold for stability evidence and a separately authorized session. The9December two-file handoff repair is now installed: read `docs/HANDOFF-REPAIR-INSTALLED-2026-12-09.md`. Ten native QNX fixture cases and the guarded transaction passed; permanent enable, worker, menu and settings were preserved. The exact fault was archived. The owner confirmed normal restart/HUD return but disconnected before post-restart machine health verification. Use `tools/verify_installed_v241_handoff_baseline.py` for current reference-car identities; preserve the original released contract. The replacement Ramp kit is now offline-qualified against `handoff-20261209` in `docs/RAMP-HANDOFF-UPGRADE-2026-12-10.md`; use `docs/NEXT-DEPLOYMENT.json` for its exact identity. Both directions retain the repaired components. Do not deploy the historical9December Ramp archive. The Linux backlog reproduction still does not establish the car's original errno or road reliability.

For authorized Mac connection work, distinguish Bavarian's diagnostic gateway from the head-unit SSH endpoint. Read the current Ethernet address and verify both routes; do not reuse a stale bound address or enter the SSH host as the diagnostic gateway. The corrected private9December session records the exact working mapping. Navigation guidance is not SSH enablement.

The10December **logs-only car visit is complete**. Read `docs/STABILITY-LOG-COLLECTION-2026-12-10.md`: Bavarian enablement and authenticated SSH succeeded,139 planned reads completed, all raw hashes and installed identities verified, and the owned SSH session was closed. All16 retained trip slots were copied. Continue analysis offline from the private original records; do not repeat the car visit or assume every morning-drive event survived retention. The reported7:30–8:05 a.m. Chicago performance-row recovery and later boost flicker remain separate questions. Keep the installed repair, settings, permanent startup and held Ramp kit unchanged.

The offline analysis is now in `docs/STABILITY-ANALYSIS-2026-12-10.md`. Reuse it: callback timestamp loss and cached-source freshness changes are reproduced; factory/Ethernet retry amplification and five retained morning RPM-staleness exits are documented. The roughly7:30 whole-row event was rotated out; do not substitute the07:31:57 boost recovery as its proof. The analysis itself made no production change; the subsequent offline correction is documented below. Preserve late-reply ownership, stale RPM/shift suppression and factory priority when qualifying the next fixes. Keep detailed sample logs separate from compact critical-event retention.

The separate10December stabilization implementation is in `docs/STABILITY-FIXES-2026-12-10.md`. Callback timing, cached provenance and post-selection route fallback are corrected; bounded critical journals and RPM exit diagnostics are added.15 host-worker cases and focused checks passed; QNX worker/supervisor artifacts compiled and passed static imports. They are **not installed or released**, and missing-reply RPM/diagnostic recovery is not solved. Both components require a matched future upgrade; old supervisors do not allocate the critical journals. The held Ramp package is unchanged and does not contain these fixes. Do not conflate new artifacts with the exact installed/public2.1.1 binaries.

## Scope and authority

Work offline unless the current user request authorizes vehicle access. No inferred permission to connect, deploy, change startup/coding/firmware, restart services, force reconnects or clear fault state. Prior session permission does not create an ongoing unattended vehicle session. User instructions determine scope and override historical task suggestions.

Keep factory firmware, profiles, configuration originals, libraries, SDK/license material, raw captures, vehicle identifiers and credentials outside public Git and release assets. Commit sanitized code/reports and exact evidence identities. Retain failed attempts. Use the existing private recovery workflow with manifest verification and downloaded readback; do not publish private links as publicly downloadable evidence.

## Preserve the installed system

Use exact baseline/candidate/menu/runtime checks and the established transaction controllers. [Normal upgrades](docs/UPGRADE-2.0.md) preserve permanent `enabled` throughout the swap and use an owned `disabled` marker for incomplete work. Normal completion is `activate`, not a one-boot `arm` followed by a forgotten commit. Trials require explicit selection.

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
