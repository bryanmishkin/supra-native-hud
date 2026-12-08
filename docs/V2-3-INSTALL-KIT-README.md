# V2.3 layout candidate — offline preparation

This release combines the V2.2.2 quality changes with three230×36 HUD layouts and native menu selection. Installed V2.2 is unchanged. This is the V2 application upgrade, not the paused full-area V3 research.

**Menu:** Media/Radio → Performance HUD → Dashboard style (Wave, Converge, Orbit) or Tach color (Cyan, White, Blue, Green, Amber, Violet). Selecting an already checked item keeps it selected. Changes save immediately; Back returns. Dashboard enable, light enable, steady/flash and the RPM slider retain their behavior. Shift indication stays amber regardless of base color. Missing style/color preferences select Wave/Cyan; invalid updates keep the worker's last accepted choice.

`hud-upgrade/v1` is exact installed V2.2 rollback; `hud-upgrade/v2` is V2.3. The separate `menu-upgrade` contains the production five-file menu plus exact V2.2 menu rollback. Preferences, logs, profile, startup and receiver firmware are preserved. The new menu deliberately retains its installed `SupraV22Settings` plugin identity to replace the existing entry instead of creating a duplicate.

## Next authorized session

1. Pull surviving logs first. Use the existing read-only health check and compare all15 installed identities. Separately compare the entire installed five-file menu and HMI/framework identities. Review fresh mount permissions and free space. Refuse any unexpected file.
2. Stage the paired HUD candidate and separate menu candidate. Cooperative freeze must finish with verified display cleanup. Switch the worker/supervisor, then replace the exact menu while the HUD remains inhibited. Keep both menu directories recoverable outside the Plugins discovery directory. No automatic remount or service restart is included.
3. Arm one boot only after both transactions verify. The owner performs the normal iDrive restart. Confirm advancing RPM/heartbeat, diagnostic logs, gears/boost, radio/navigation return, and normal displays.
4. Through the physical knob, select all three styles and a tach color; check the other four controls. After a normal restart confirm the selections persist. Windshield readability and colors require this physical check. Do not induce high RPM while parked. No additional endurance experiment is introduced. The generic controller still enforces its original five-minute acceptance duration; the prior session-specific waiver did not change that code. If the owner again elects shortened acceptance, reuse and explicitly record the reviewed duration-only exception while preserving every identity, fault, same-boot/worker, factory-return and progress check. Do not claim a five-minute pass or silently bypass this gate.
5. Collect evidence before accepting the trial. A failed or interrupted trial remains inhibited; restore the exact V2.2 HUD pair and menu, verify both, and use the existing owner-restart acceptance workflow. Do not clear unknown fault/cleanup state.

The controllers default to offline plans. From this release directory:

```sh
python3 hud-upgrade/tools/v2_upgrade.py preflight --kit hud-upgrade
python3 hud-upgrade/tools/v23_menu_upgrade.py preflight --package menu-upgrade --hud-kit hud-upgrade
```

HUD phases remain `preflight`, `stage`, `freeze`, `switch`, `arm`, `observe`, `collect`, `commit`, and `verify-candidate`. Menu phases are `preflight`, `stage`, `activate`, `verify`, and `rollback`; mutation also requires the explicit fresh writable-storage review flag. These commands must not be executed against the car without a newly authorized session. Menu replacement uses two guarded renames, not an atomic directory exchange. An interruption between them temporarily removes discovery; recovery restores the retained exact directory before a restart. Startup itself is unchanged.

Rollback retains style/color preference files, which V2.2 ignores, and keeps retired candidate files for recovery. It does not silently delete evidence. QNX compilation/static imports, emulator execution, full head-unit reboot and physical drive behavior are separate claims.
