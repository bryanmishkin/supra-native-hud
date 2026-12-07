# Native menu to HUD — combined offline verification

**All four menu controls changed the actual rendered HUD, and the saved settings survived separate HMI and HUD-supervisor application restarts.** The completed run contains16 stages,2967 accepted receiver transactions,486 actual image uploads and873 complete230×36 source-to-display matches across12 visible stages. Four withdrawn/off stages each match both complete baseline displays exactly: zero changed pixels. Installed repaired V2.1, the car, original receiver inputs and V4 remain unchanged.

## What ran

The captured QNX HmiMain3D/native widgets execute the instrumented production sliderF callbacks. Host controller inputs enter the existing native input queue. No host call invokes a settings callback, chooses a replacement model value or draws the menu.

The native HMI reads its real saved preference files. A separate read-only observer mirrors those exact tiny values into the host test environment, where the **real V2.2 supervisor and worker** read them through their normal preference code. This is an explicit filesystem seam between two emulators; on the physical head unit these components use the same persistent directory. The observer is not an installable component. It accepts complete four-file rounds only and checks the extra newline printed from saved content.80 rounds were admitted; three interleaved serial-log rounds were rejected without changing preferences, then later complete rounds were accepted. Original serial bytes and rejection offsets are retained.

The worker renders, encodes, uploads, swaps and removes its own resources through a loopback relay into the **unchanged paired008 receiver**. Factory lease observations use the existing supervisor test boundary. RPM6500, diagnostic gear6 after the initial sequence, absolute200kPa/ambient100kPa (14.503774PSI), and sport readings are simulated. This is not live vehicle telemetry or a full factory-alert census.

The displayed region remains the proven230×36 area at receiver coordinates(207,55). This work does not resume V3 or claim a full408×132 stock path.

## Control evidence

| Native action | Actual receiver result |
| --- | --- |
| Disable/enable shift light | Indicator disappears/returns while the dashboard remains present |
| Flash/steady | Both native flash phases captured; steady remains lit above threshold |
| Rotate threshold6500→6600 at simulated6500RPM | Indicator becomes inactive; lowering to6500 activates it again |
| Dashboard Off/On | Real supervisor cleans and reaps its worker, restores complete factory displays, then readmits the worker on On |
| Restart with Off/Off/Flash/6700 saved | Fresh HMI restores all four values; fresh supervisor stays off; menu On resumes the HUD with the restored disabled light |
| Enable light after restart, then lower6700→6500 | Restored threshold first keeps the light inactive; lowered threshold activates the restored flashing mode |
| Final Off and shutdown | No owned image resources remain; supervisor and paired runner exit0; complete HUD/cluster match baseline |

The analyzer correlates native saved-value rounds, actual wire uploads and full displayed frame bytes. It excludes the first second of each observation window to allow normal preference polling/native scene transitions; no cross-emulator response-time claim is made. This is application-process persistence, **not** a physical head-unit reboot or power-loss durability test.

## Preserved failed run

RunA passed the initial controls and restored settings, then the test relay delivered an accumulated backlog of transport cookies after a long worker-off interval. The worker stopped with `cookie bound` and verified image cleanup; the supervisor quarantined the unexpected clean exit. That is a failed combined run, not receiver rejection or successful restart acceptance.

RunB fixes only the relay's idle connection ownership. While no worker exists, it records and consumes complete native transport cookies. Any unsolicited application response fails the test. Worker validation, cookie bounds and native acknowledgements are unchanged. The complete corrected run passes, including post-restart rendering and clean shutdown. Both runs and the initial relative-profile launch failure remain private.

## Exact production package check

A separate fresh HMI emulator loaded the exact five-file production package, with library SHA-256 `f3bc8195f1c62855fcb3608be58975d8639e4bf69b612fd89ab5896bbfce2512`. No instrumented callbacks or added XML focus events were present. Native controller inputs opened Performance HUD from Media/Radio, entered the RPM slider, changed 6500 to 6700, returned and reopened with 6700 retained, then returned to the factory Media page. Eight original native screenshots and read-only scene snapshots record these steps. The [sanitized production result](evidence/v22-production-menu-20261207.json) pins every package file and screenshot.

The first input attempt ran before the native page registry finished loading. Its black screenshots and missing-widget failure are retained separately; they are not acceptance evidence. The corrected driver waits for the actual registered Media entry and establishes its initial focus through native controller inputs. It does not change the application or call callbacks directly. The production run uses the same disclosed HMI graphics/input/platform accommodations, including remaining background/slider-track rendering artifacts. It is not a physical head-unit execution.

Both emulator processes were stopped through their normal control channels after verification. The production launcher exited zero; its owned QEMU process is absent. This additional smoke test does not replace the combined instrumented four-control test or broaden process-restart persistence into a full vehicle reboot claim.

## Implementation and installation boundary

`tools/v22_menu_hud/` supplies the observer, combined runner, pixel/lifecycle analyzer and separate production-package check. `tests/test_v22_menu_bridge.py` covers incomplete/malformed/duplicate observations, absence, repeated values and refusal to derive preferences from UI state alone.

The [installation review](V2-2-INSTALL-REVIEW-2026-12-07.md) describes the exact two-binary HUD upgrade, five-file production menu, guarded staging/activation, and repaired-V2.1 plus menu rollback.17 new observer/menu transaction tests and56 existing V2.2 upgrade tests pass. Host shell tests exercise the actual generated exclusive-write/inventory/rename commands; they do not establish target filesystem permissions.

Fresh physical runtime identities, plugin storage/ownership, physical menu entry/knob behavior and full head-unit reboot persistence remain target checks. No vehicle connection, installation, remount, coding/startup change, service restart or receiver modification was performed.

Private evidence: `outputs/v22-menu-hud-20261207/`; original native screenshots under `cache/runs/combined-b/`; full receiver captures, raw wire records, saved-value bridge journal, host process evidence and analysis under `combined/`. Firmware/profile bytes and built artifacts remain outside Git. The sanitized result is `docs/evidence/v22-menu-hud-combined-20261207.json`.
