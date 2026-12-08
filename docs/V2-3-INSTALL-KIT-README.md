# V2.3 upgrade and persistence correction

**Current car: V2.3 programs and menus are already installed. Do not run a full install again.** Use the [persistence-only correction](V2-3-PERSISTENCE-RECOVERY-2026-12-08.md): fresh inspection, existing native enable/readback, one owner-performed normal restart, short read-only health and separate visible confirmation. No repeat menu session or five-minute trial. This correction remains unapplied while the owner is away.

The full-upgrade instructions below apply to a future authorized permanent upgrade from the exact V2.2 baseline, using the current controller. V2.3 combines V2.2.2 quality changes with three230×36 layouts and native menu selection. Existing immutable release archives retain their historical controller and README; use the new controller supplement, not their old automatic one-boot flow.

**Menu:** Media/Radio → Performance HUD → Dashboard style (Wave, Converge, Orbit) or Tach color (Cyan, White, Blue, Green, Amber, Violet). Selecting an already checked item keeps it selected. Changes save immediately; Back returns. Dashboard enable, light enable, steady/flash and the RPM slider retain their behavior. Shift indication stays amber regardless of base color. Missing style/color preferences select Wave/Cyan; invalid updates keep the worker's last accepted choice.

`hud-upgrade/v1` is exact installed V2.2 rollback; `hud-upgrade/v2` is V2.3. The separate `menu-upgrade` contains the production five-file menu plus exact V2.2 menu rollback. Preferences, logs, profile, startup and receiver firmware are preserved. The new menu deliberately retains its installed `SupraV22Settings` plugin identity to replace the existing entry instead of creating a duplicate.

## Future permanent upgrades

1. Pull surviving logs first. Use the existing read-only health check and compare all15 installed identities. Separately compare the entire installed five-file menu and HMI/framework identities. Review fresh mount permissions and free space. Refuse any unexpected file.
2. Stage the paired HUD candidate and separate menu candidate. Cooperative freeze must finish with verified display cleanup. Switch the worker/supervisor, then replace the exact menu while the HUD remains inhibited. Keep both menu directories recoverable outside the Plugins discovery directory. No automatic remount or service restart is included.
3. Permanent enable remains in place throughout the swap. After both transactions verify and menu storage is read-only again, use HUD `activate --menu-package menu-upgrade`. This checks exact candidate/menu/runtime and rollback bytes, the saved/live permanent setting and absence of a pending trial, then removes only the upgrade's exact temporary inhibition. No separate post-boot commit is needed to retain startup.
4. The owner performs one normal iDrive restart. Use the short read-only `verify-candidate` check and record the owner's visible updating HUD separately. Any further menu/readability or driving assessment is a separate task; it does not turn permanent startup back into a one-boot trial.
5. A failed or interrupted swap remains inhibited until resolved. Restore the exact menu first, then the exact HUD pair; verify both and permanent enable. Do not clear an unknown fault. A lost activation reply is resolved by exact readback/retry, not by reinstalling or rearming.

The controllers default to offline plans. From this release directory:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/v23_menu_upgrade.py preflight --package menu-upgrade --hud-kit hud-upgrade
python3 hud-upgrade/tools/v2_upgrade.py activate --kit hud-upgrade --menu-package menu-upgrade
```

Normal HUD phases are `preflight`, `stage`, `freeze`, `switch`, `activate`, `collect`, and `verify-candidate`. Menu phases remain `preflight`, `stage`, `activate`, `verify`, and `rollback`; mutation also requires the explicit fresh writable-storage review flag. `arm` now refuses unless `--temporary-trial` is supplied. That explicitly selected research path retains its separate acceptance/commit requirements; it is not the normal permanent upgrade or current correction. These commands default offline and must not execute without an authorized connection. Menu replacement uses two guarded renames, not an atomic directory exchange. An interruption between them temporarily removes discovery; recovery restores the retained exact directory before a restart. Native startup files and firmware are unchanged.

Rollback retains style/color preference files, which V2.2 ignores, and keeps retired candidate files for recovery. It does not silently delete evidence. QNX compilation/static imports, emulator execution, full head-unit reboot and physical drive behavior are separate claims.
