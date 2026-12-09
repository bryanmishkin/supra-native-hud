# Agent entry point

Read [current status](APP-STATUS.md), the [HUD development guide](docs/HUD-DEVELOPMENT-GUIDE.md), and the relevant dated evidence before changing anything. This file contains current rules; the old chronological entry-point history is linked in [documentation history](docs/DOCUMENTATION-HISTORY.md).

## Current identity and branches

- Current public **2.0.1 is internal 2.3.1**; use tag `v2.0.1` and its worker-only upgrade instructions.
- Original public **2.0.0 is internal V2.3**, released at tag `v2.0.0` (`deb80ea14cb2e783361517609a96affc64ac91e1`). Preserve exact binaries, internal paths/plugin names and immutable release assets.
- The reference car now runs **2.0.1/internal 2.3.1**, the worker-only timing patch, permanently enabled and restart-verified. Published `v2.0.0` stays unchanged. Its session is closed; no reinstall, persistence repair or five-minute test is pending. See `docs/V2-0-1-INSTALLED-2026-12-08.md`.
- `v2-ux` holds active HUD engineering. Default `main` has current landing documentation but is not the 2.0 source baseline; use the release tag for reproducible builds. V4 has its own `v4-live-navigation` branch and owner.
- Public2.1 development uses internal `SUPRA_V24`/`SUPRA_V24_SETTINGS`, separate `display-profile-v21` preferences and selected-only standard diagnostics. The exact offline upgrade kit and combined native-menu/stock-receiver qualification are complete; it is not installed or released. Read `docs/PUBLIC-2.1-PACKAGE-2026-12-08.md` and its remaining qualification gates; preserve installed2.0.1 and its immutable release.
- Inspect current HEAD, status and worktrees before editing. Preserve newer work, `tools/v22_settings_ux/`, menu-placement research, V4, private rollback and original inputs. Never merge unrelated research to update the landing page.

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
