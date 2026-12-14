> **Superseded 14 December:** this exact candidate is suspended after two unexpected physical head-unit restarts. Restore/recovery history is preserved; do not execute another trial from this handoff. [Current decision](DUAL-CAR-TRIAL-2026-12-14.md).

# Dual-display stationary-trial handoff — 12 December 2026

**Current decision: ready for review and a separately authorized 120-second stationary car trial.** Runs 34 and 35 pass the complete lifecycle on two fresh boots with identical emulator configuration. The exact compiled application, native menus and 2.2 rollback exist. Physical secondary Screen routing and head-unit runtime acceptance are the next evidence, not established results. Permanent installation remains disabled. Installed 2.2, settings and permanent startup are unchanged.

This is the current handoff. Earlier versions of this file are historical evidence, not additional instructions. Detailed successful and failed controls remain in [the SPI/startup report](DUAL-SPI-STARTUP-2026-12-12.md) and [development ledger](DUAL-DISPLAY-2026-12-12.md).

## Candidate and preservation

Branch:`feature/dual-display-20261212`. The candidate preserves existing HUD layouts, fast RPM/first-on shift behavior, recovery and the single diagnostic owner. Mirror remains the default. Independent adds Performance, Vehicle Health or four configurable fields below the existing mirrored strip. Cluster-only operation works when the HUD is off. HUD-on/cluster-FactoryOnly remains unavailable and is not presented as a working switch. No history graph or navigation implementation is included.

The measured cluster source is460×237, with414×219 changed pixels in the receiver's1280×480 image; the HUD stays230×36. Native My Vehicle menu persistence is qualified separately. Host Screen forwarding, simulated telemetry and factory callers remain disclosed integration fixtures. Physical secondary-output routing, all warning/assistance priorities and road endurance remain unverified.

Exact QNX artifacts:

| Component | SHA-256 |
| --- | --- |
| Supervisor | `b2b87963093f61a741ecf2ac6e4aabfc805f01bf68b9d09553d5acdb185a9eb1` |
| Worker | `6973786c55788afa37c364f4554e071b273aa1204458f660ea4f113a696a760a` |
| Owned cluster helper | `96ea16a2b3cdcdd992252b24e51bfa21171d20fa4f98f28c18574a619b04c5c8` |
| Native menu library | `6de9f4b15f33a1e1cb9949e02a9a66d33f4f459c320d01a6c2658fa0656afb17` |

The retained QNX6.5 GCC4.4.2 build is ARM32 little-endian EABI5 with interpreter`/usr/lib/ldqnx.so.2`. Static retained-library import checks pass; this is not target execution. The target guard-source rehearsal used actual QNX processes with inert children:120.148s clean stop,103ms early exit,128.112s forced stop including grace. Forced stop records unknown graphics cleanup.

## Package and qualification gate

The selected bounded-trial package is `upgrade-kit-09`. Its final source commit, ZIP identity and verification receipt are recorded separately in `DUAL-NEXT-TRIAL.json`; use those identities, not earlier review kits. It contains exact candidate/menu and 2.2 rollback bytes, the pinned sync utility, self-contained controller dependencies, the closed runs 34/35 qualification receipt and the separate Screen inventory tool. All twelve CLI phases are inspected offline outside the checkout. The inventory is not installed or automatically started.

The inventory SHA-256 is `c222d1b204aecbe41ee1ef7c83b0ead10d167844f39568c1cfeb18b8ba4e1d30`. It inspects and releases its own Screen context without creating or posting a window. Retained target/import and native Screen/menu audit receipts are packaged alongside it.

`installation_ready` remains false for a bounded trial. A separate`stationary_trial_ready` receipt must match every packaged artifact and establish two successful fresh boots with identical emulator configuration. Each boot must pass both90-second visible-update sequences, the actual120-second supervisor guard, every handoff/restart, exact restoration of both complete displays and native-error checks. Source/posted-frame acknowledgments cannot substitute for pixels.

The controller checks the receipt before constructing a target connection. A valid bounded-trial receipt permits trial/recovery phases only; permanent`activate` remains refused. The selected package carries the verified repeat receipt; older unqualified review packages still refuse every target phase. A candidate's successful compilation or one passing boot does not alter this gate.

For offline inspection only:

```text
python3 -I PACKAGE/hud-upgrade/tools/dual_display_20261212/upgrade.py preflight --kit PACKAGE
```

## Proposed separately authorized car sequence

No part of this sequence has been applied. It becomes executable only after the offline gate passes and the owner authorizes the session.

1. Save logs first, then verify the exact installed2.2 runtime/menu/handoff, settings bytes/absences, permanent enable, storage and current factory-display state. Reject an unexpected baseline. Retain current target hashes locally before mutation.
2. Run the already-built read-only Screen inventory. Confirm the retained OTHER2 secondary-output identity/geometry and that the candidate's private surface/window is unowned. Target loader/self-checks must pass. An absent/mismatched output ends the experiment before custom drawing; it does not authorize adopting factory windows or changing coding.
3. Stage the exact runtime and menu candidate plus exact rollback. Use the existing transaction inhibition and verified clean stop. Review menu-storage permissions freshly; the controller never remounts on its own. Preserve all eight original settings/absences, permanent`enabled`, existing boot gates and handoff hook. There is no starter configuration or firmware diff.
4. Install the owned application/menu files and select`activate-trial`, not permanent`activate` or the old one-boot arm. Restore menu read-only protection. The durable request is`SUPRA-DUAL-BOOT-TRIAL-1\n120\n` in the private release directory. Then use the owner's normal restart: the resident's factory monitor must observe the original connection beginning. A fresh midstream supervisor is not an equivalent test.
5. During the120-second application window, verify Mirror and then Independent panels using native My Vehicle controls. Require distinct actual panels, expected geometry, fresh HUD/shift behavior, and an ordinary factory handoff with return. Do not infer physical routing from Screen posts. If time runs out, retain incomplete coverage; do not extend the deadline implicitly.
6. The supervisor atomically consumes its request, stops only its owned resident/process group at120seconds, and allows an8-second shutdown grace. Inspect both physical displays, retain the guard/worker/native results and target Screen state, and verify clean ownership before restoration.
7. Restore the exact original menu first, restore menu read-only protection, then restore the exact2.2 executables and remove only the exact owned helper/trial markers. Verify baseline bytes, settings and permanent enable. Confirm2.2 on the owner's normal restart. Plan for a candidate restart **and** a restoration restart; a consumed token does not restore baseline executable files.

The trial does not become permanent even if it looks correct. Its result determines physical compatibility and any further installation decision. The installed HUD's selected view need not be overwritten just to exercise cluster modes. New cluster preferences are separately owned; rollback retains them without affecting baseline HUD behavior.

## Recovery and refusal behavior

The actual package controller passed110 interrupted trial/rollback cases and14 refusals using a real host filesystem. Health, process stopping and mount state are fixtures. Earlier normal-transaction controls passed94 interruptions and five refusals. No physical transaction has been executed.

A consumed trial requires its own complete result: successful child exit, empty owned process group, recorded native cleanup, complete evidence and unchanged permanent enable. An old`STOPPED` record is insufficient. Missing, forced or incomplete cleanup refuses automatic rollback and relaunch. Preserve logs and the exact rollback kit; do not kill factory processes, clear a fault, repeat the token or patch receiver state to manufacture recovery. An unexpected target failure requires review of its actual state before the next action.

The guard never automatically restores2.2. Permanent enable is preserved throughout, but the consumed one-shot marker prevents the trial from silently repeating. Verified rollback removes only matching trial markers while transaction inhibition still protects the byte swap. Existing unknown markers, helper hashes, partial files or baseline differences refuse mutation.

## Evidence and remaining boundary

| Closed receiver boot | Full states / posts | Automatic stop | Complete-display restoration |
| --- | --- | --- | --- |
| 34 | 55 / 3,057 | 120.075 seconds; clean owned exit | All six images match baseline |
| 35, identical fresh boot | 55 / 3,055 | 120.068 seconds; clean owned exit | All six images match baseline |

Each boot includes two 90-second visible-update holds, factory handoffs, mode transitions and a restarted sequence. Both have zero native capture-start/supervision errors and zero SPI-wait209 records. The visible-progress maximum unchanged observation was 1.359 seconds for the deliberately slow-changing test source; this is not a refresh-rate, RPM-age or optical-latency measurement. Earlier matched host shift tests remain separate: maximum 24 ms for dual rendering and 21 ms with a delayed optional post.

The successful change fixes native external-interrupt enable/set/clear and pending-mask behavior in a disposable emulator peripheral model. It does not modify receiver firmware, force native callbacks or manufacture acknowledgments. Original receiver inputs match their hashes. The earlier failed boots and exact native-driver control remain retained; the accepted runs use no debugger or native instruction-observation plugin.

[M26 native IRQ investigation and failed controls](https://drive.google.com/file/d/1G1i55eOOxSKLAaogpowfDBrF4barrQQH/view) and its [26-archive index](https://drive.google.com/file/d/1m2szMKzNqwOt7SuNzTUAFqiPJT1K50Xh/view) passed downloaded readback. [M27 qualified-trial archive](https://drive.google.com/file/d/1d9Kxs_fqczFz0juYGGZqBwigHPVn3QOv/view) contains both passing boots, actual receiver screenshots/sequence, the exact package and rehearsal. Downloaded readback verifies all 2,301 manifest entries, both nested packages and exact source snapshot `d8c2f3f108cf33a92a8e9af12af43de490b71076`. The [27-archive index](https://drive.google.com/file/d/1m24DFAwSIQ8E4vcVhIh8p1rz5umfzzU0/view) also matches downloaded bytes. Package-source snapshot is `80607298ac8f50fbd913b6f0fc6155820cf76ba3`; the package ZIP SHA-256 is `7fceb7c246b1128593f58dd6c3262911b254b4a55ee44ab798eb717b71afabc0`. Later recovery checkpoints record these verifications without rebuilding the target artifacts.

No further emulator replay is required solely to repeat these passing checks. The next useful step is the separately authorized stationary trial above. The candidate requires no receiver firmware change or starter-file edit. It still requires temporary application/menu replacement and two normal restarts including restoration. A missing physical secondary output, loader failure or uncertain cleanup ends the trial at that concrete boundary; none authorizes changing factory routing or bypassing recovery checks.
