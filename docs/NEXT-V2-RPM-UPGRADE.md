# V2 timing patch: public 2.0.1 / internal 2.3.1

**Installed on the reference car on 8 December 2026**, after the preparation below: [target execution, permanent startup and timing evidence](V2-0-1-INSTALLED-2026-12-08.md). Public 2.0 release assets remain unchanged; 2.0.1 is packaged separately at `v2.0.1`. This document retains the preparation and upgrade contract, not a pending request to repeat the completed installation. The 8 December car comparison supports selecting the 10 ms response-paced RPM path: 95th-percentile consumed receipt gaps 15 ms, receipt-to-selection-ACK 17 ms, maximum 27 ms. Those are not ECU acquisition or physical windshield times. See [vehicle evidence](HUD-RPM-CAR-2026-12-08.md).

The candidate changes only the worker. It explicitly enables 10 ms response pacing and callback wakeups, and reads the selection-ACK clock once for internally consistent log fields. The supervisor, menus, graphics, diagnostic owner, gear mapping, persistent startup and saved settings are retained. The public 2.0 release/tag/assets and historical build recipe are not changed.

## Offline package

`environment/build-v231-timing.sh` requires a new private `V231_OUTPUT` and builds only the worker using the retained licensed QNX 6.5 SDK. `tools/prepare_v231_upgrade.py` takes the exact released HUD kit, unchanged menu package, newly audited worker and retained runtime libraries. It refuses another baseline or existing output and includes exact public 2.0 rollback. The unchanged-menu directory is for verification, **not menu deployment**.

The historical `v1`/`v2` package directory names mean installed 2.3 / candidate 2.3.1 here; the manifest gives both internal and public versions. `v2_upgrade.py` validates the 15-file installed baseline and refuses a changed supervisor in this patch. The ordinary transaction retains permanent `enabled`; it uses temporary owned inhibition during the swap and finishes with `activate`, not one-boot `arm`.

## Upgrade contract used for the completed authorized connection

Pull surviving logs first. Verify the exact installed2.0 files, unchanged menu, settings, activation/fault state and advancing RPM/heartbeat. Stop at a mismatch or unresolved fault. Stage/read back the candidate and perform its target loader/diagnostic self-checks before pausing the HUD. Retain current settings byte-for-byte, including the owner's color change.

Use the existing transaction's `stage`, clean `freeze`, `switch`, then `activate --menu-package <kit>/unchanged-menu`. The supervisor's identical bytes make its swap a no-op. Do not call the menu staging/activation commands. Do not rewrite factory startup, firmware or preferences. Keep the exact released worker rollback available. No five-minute acceptance or full reinstall is required by this patch procedure.

After evidence retrieval and verified activation, the owner performs one normal restart. Check the expected worker hash, advancing RPM/heartbeat and settings/permanent enable. A short visible/factory-handoff confirmation qualifies that installation; the earlier vehicle 10 ms test is a precursor, not target execution of this rebuilt binary. Finish by disconnecting. A timeout or uncertain cleanup is not completion and never authorizes deleting evidence.

Longer road reliability, ECU source age, physical scanout and exhaustive warning coverage remain separate qualifications. The10ms minimum is not a guaranteed 100 Hz fresh engine feed or a promised 25 ms physical shift cue.

## Build and qualification completed

Worker SHA-256: `9e76ee379ebd3b189bf554b00fe2b0351cebf988d314a7614e100bdd3b815bf6`.

The new ARM32 little-endian QNX executable compiled with the retained licensed GCC 4.4.2 toolchain. Interpreter `/usr/lib/ldqnx.so.2`, EABI flags `0x5000002`, architecture and versioned imports match the accepted baseline; no unresolved strong imports remain. Twelve optional weak toolchain imports remain disclosed by the static audit. These original build checks are compilation/static validation. Subsequent QNX self-checks and installed execution are documented separately in the installation report.

The only runtime-source change from the vehicle-tested timing tree is the single-clock ACK log statement; the separate build script selects the already tested 10 ms path. Host production-worker/renderer tests with a disclosed modeled source and loopback graphics peer passed: 11 complete steady crossings and 11 flashing crossings, zero missed ON windows or first-frame-OFF errors. Maximum modeled crossing-to-selection times were 18.69 ms and 17.47 ms. Source loss withdrew with complete cleanup, factory handoff cleaned up in 14.29 ms, and STOP in 4.21 ms. These do not replace physical windshield timing or new target execution.

All 1,215 selected records from five new journals pass the unchanged strict timestamp analyzer. The controller/persistence suite ran 147 successful tests, including power-cut recovery, unknown-state refusals, unchanged supervisor, retained preferences/permanent enable, required menu verification, and normal host boot-gate behavior with disclosed inert factory stand-ins. The 46-file portable package passed its manifest and default no-I/O plan checks. [Qualification evidence](evidence/v231-timing-build-20261208.json).

Private kit: `outputs/v231-timing-20261208/upgrade-kit`. Its target loader checks and bounded worker upgrade have now completed on the reference car. Retain the kit for exact recovery; do not rerun the old-baseline upgrade against an already updated installation. The original GitHub release is unchanged; 2.0.1 is a separate patch release.
