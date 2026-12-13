# Dual-display stationary-trial handoff — 12 December 2026

**Current decision: not yet ready for the car.** The compiled application and exact rollback exist. Run32 passes the entire serial receiver lifecycle, but the identical fresh boot33 fails factory initialization before custom drawing. An interrupt-setup observation is investigating this specific emulator prerequisite. The package requires a verified repeat before it can permit a bounded trial. Installed2.2, settings and permanent startup remain unchanged.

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

The latest review transaction package is`upgrade-kit-07`, source`9c19b4c57abd7f8f92c5cc9ca6cdc1fcac4f25b5`, ZIP SHA-256`b34d1ceb3b67025b02edbe460c796a8a3462e2da7de6b2099b0a8d2475607739`. It contains exact candidate/menu and2.2 rollback bytes, the pinned sync utility and self-contained controller dependencies. All twelve CLI phases run offline outside the checkout; every archive byte and nested checksum manifest was verified. This package remains unqualified for target use.

`installation_ready` remains false for a bounded trial. A separate`stationary_trial_ready` receipt must match every packaged artifact and establish two successful fresh boots with identical emulator configuration. Each boot must pass both90-second visible-update sequences, the actual120-second supervisor guard, every handoff/restart, exact restoration of both complete displays and native-error checks. Source/posted-frame acknowledgments cannot substitute for pixels.

The controller checks the receipt before constructing a target connection. A valid bounded-trial receipt permits trial/recovery phases only; permanent`activate` remains refused. The current unqualified package refuses all target phases. A candidate's successful compilation or one passing boot does not alter this gate.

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

Run32:55states/3,109posts; guard stop120.116s; exact complete HUD/cluster restoration for all three phases; zero native reset/capture-start failures. Run33:factory initialization failed,104 acknowledgments then107.920GPseconds without another; no custom application drawing. These are separate outcomes, not a qualified repeat.

[M25 source, successful/failed serial evidence and packages](https://drive.google.com/file/d/1IhL1rw1mLs0K1H_IwIuW_-hfH1qas98H/view) passed downloaded readback:2,331 manifest entries, both nested61-file packages and the exact Git source archive. [25-archive index](https://drive.google.com/file/d/1-GNQ58vBwHYVKDCaw5O0nVYhQ6ZTZbD9/view) also matches downloaded bytes. Run33 and later observations are newer local evidence pending their next verified checkpoint.

The immediate remaining offline requirement is reproducible native factory startup and repeated visible lifecycle with the same emulator model. Physical Screen routing remains a separate stationary-trial question after that gate; no firmware modification, new diagnostic owner or vehicle action is authorized by this handoff.
