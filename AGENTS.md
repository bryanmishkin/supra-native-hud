# Agent entry point

Read [current status](APP-STATUS.md), the [HUD development guide](docs/HUD-DEVELOPMENT-GUIDE.md), and the relevant dated evidence before changing anything. This file contains current rules; the old chronological entry-point history is linked in [documentation history](docs/DOCUMENTATION-HISTORY.md).

## Current identity and branches

- Current public **2.0.1 is internal 2.3.1**; use tag `v2.0.1` and its worker-only upgrade instructions.
- Original public **2.0.0 is internal V2.3**, released at tag `v2.0.0` (`deb80ea14cb2e783361517609a96affc64ac91e1`). Preserve exact binaries, internal paths/plugin names and immutable release assets.
- The reference car now has the **public2.1/internal2.4 candidate**, permanently activated before one owner-operated restart. The owner confirmed HUD return, then reported all five additional diagnostic readings blank. Post-restart machine access failed. Acceptance is incomplete, session closed; see `docs/PUBLIC-2.1-INSTALLED-2026-12-09.md`. Exact2.0.1 rollback remains saved. The offline scheduling correction is not installed; do not confuse its new worker with installed bytes.
- `v2-ux` holds active HUD engineering. Default `main` has current landing documentation but is not the 2.0 source baseline; use the release tag for reproducible builds. V4 has its own `v4-live-navigation` branch and owner.
- Public2.1 development uses internal `SUPRA_V24`/`SUPRA_V24_SETTINGS`, separate `display-profile-v21` preferences and selected-only standard diagnostics. The exact offline upgrade kit and combined native-menu/stock-receiver qualification are complete; the candidate is installed but failed extra-metric vehicle acceptance and is not released. Read `docs/PUBLIC-2.1-PACKAGE-2026-12-08.md` and its remaining qualification gates; preserve installed candidate state, exact2.0.1 rollback and immutable releases. See `docs/PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md` before further metric work.
- Inspect current HEAD, status and worktrees before editing. Preserve newer work, `tools/v22_settings_ux/`, menu-placement research, V4, private rollback and original inputs. Never merge unrelated research to update the landing page.

The9December factory metric probe and restoration are now complete. Read `docs/FACTORY-METRICS-CAR-2026-12-09.md` and `docs/FACTORY-METRICS-FIX-2026-12-09.md`: the restored installed worker is still `0e2cf7d...`; the separate reviewed correction is `bd2fa99...`. Use the pinned worker-only kit in `docs/NEXT-FACTORY-METRICS-UPGRADE.md`, preserving the current menu and permanent enable. Do not rerun the service-discovery probe or conflate its target execution with the new binary.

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
