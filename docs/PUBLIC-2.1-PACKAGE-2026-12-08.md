# Public2.1 upgrade package —8December2026

**9December follow-up:** This exact candidate was installed; startup returned, but the five added metrics failed vehicle acceptance. Do not deploy this kit as a fully qualified release. See [the installation record](PUBLIC-2.1-INSTALLED-2026-12-09.md) and [separate offline worker correction](PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md). The original package/rollback hashes below are retained unchanged.

An exact reference-car candidate kit is prepared offline. It upgrades installed **public2.0.1/internal2.3.1** to **public2.1/internal2.4** and retains byte-exact2.0.1 worker/menu rollback. It is not installed, released or a claim that current-trip dropouts are resolved. [Package instructions and next-car sequence](PUBLIC-2.1-UPGRADE-KIT.md).

## Exact contents

| Component | SHA-256 / behavior |
| --- | --- |
| Installed rollback worker | `9e76ee379ebd3b189bf554b00fe2b0351cebf988d314a7614e100bdd3b815bf6` |
| Candidate worker | `0e2cf7dadc91ddc6b192b500f9f062ea4b8204f0cd763d4e38f54377a4ec862a` |
| Unchanged resident | `bef7f6faff2c648566ac0959dc0c93a65a845d73ce3317793a85c5af0f2805af` |
| Candidate native menu library | `00106ef7ed7999c6b5cc3683eabec4a72f1715927b2868e9b6e44c327c79bbce` |
| Candidate native menu XML | `33bd936eeae1dda17d12dec4c425b6a088567d13a572d5ddf8c2495697544835` |
| Candidate text ZIP | `682e2695cf3684593d79d4bee90f2518d4fe97176ca4ae3fe4756622b84352d5` |
| Manifest/images | Exact unchanged native-tested bytes; full five-file pins in `v24_menu_upgrade.py` |

No worker, resident or menu was rebuilt for packaging. The existing licensed QNX6.5 ARMv7LE GCC4.4.2 artifacts are reused. Repeated dependency/import auditing passed against retained target libraries; the shared menu uses the existing dedicated43-word PluginApp vtable audit. Static checks are not target-worker execution. The exact menu's39 native warning-color selections and page-reopen result are copied into the kit with original package identities and owned-emulator cleanup evidence.

The private kit includes15 exact baseline files, the unchanged resident and new worker, five candidate menu files, five exact old menu files, pinned sync support and portable transaction controllers. Startup/profile originals remain private and are verified, not modified. All files have local checksum lists. The kit works without the working checkout for default offline inspection. The source, manifests, reports and failure-test code are appropriate for Git; the private kit itself is not a public release asset.

## Transaction implementation

`verify_installed_v231_baseline.py` adds the exact current baseline. `prepare_public21_upgrade.py` refuses an unexpected source kit, changed rollback bytes, worker or any menu member. It reuses the existing15-file contract and established transaction rather than creating another installer.

`supra-v24-upgrade-1` preserves the exact resident, requires the reviewed worker, checks internal/public labels, retains permanent `enabled` throughout switching, and requires the exact companion menu plus restored read-only protection before normal `activate`. No arm/commit trial is needed. The menu subclass reuses the existing exact-owned five-file rename and failure-recovery implementation. For this new format, HUD rollback additionally verifies the **restored original menu before any worker replacement or release of inhibition**. Unknown/partial stage contents and fault markers remain refusals.

`collect-baseline` is a read-only addition: it verifies the installed baseline and reads available logs even if the HUD is unhealthy. Existing `collect` retains its candidate-version behavior. Collection includes active/previous pressure journals, error rotations, all16 trip slots and available preferences. The full session collector must still preserve fault/process/clock evidence and report missing windows. No new network-access mechanism is introduced.

All six legacy preference files and any new `display-profile-v21` are untouched by upgrade/rollback. The new profile is only changed by the ordinary candidate menu. Full per-metric timing remains opt-in; the unchanged resident does not enable it implicitly.

## Offline results

- **246 unique transaction tests passed**, deduplicating inherited test IDs across the old/new suites. This includes16 new candidate tests.
- New contract refusal tests reject another baseline, a rebuilt worker, changed XML even with an edited local manifest, rehearsal menus and changed rollback bytes.
- Real host filesystem tests exercise the actual worker and menu controllers together: refuse candidate startup before menu activation, preserve permanent enable, refuse old-worker rollback while the new menu is still installed, then restore the exact old menu/worker in order.
- Existing interruption matrices run against the new menu subclass: every activation/rollback rename or sync cut resumes or rolls back; partial staging, extra files, symlinks and unknown recovery files are refused. Unrelated plugin bytes are preserved.
- New activation cut controls retain permanent enable, avoid trial tokens and finish by retry. Read-only protection is required for activation and rollback. All seven preference files survive roundtrip.
- Baseline collection retains logs without mutation even with `worker_running=false`. Packaged default commands run from an unrelated working directory and open no target connection. Every checksum is verified.

Two preparation failures are retained: the first packager incorrectly applied an executable/interpreter requirement to the shared menu; it now calls the existing dedicated menu auditor without weakening the executable gate. A misplaced assertion in the new host combined test produced a `NameError`; the test structure was corrected, then all246 tests passed. Neither failure executed target code or changed candidate artifacts.

## Scope and next decision

The [new native-menu → stock paired-receiver run](PUBLIC-2.1-COMBINED-2026-12-08.md) now passes 1,414 complete230×36 matches, native HMI and supervisor process restarts, and exact restoration of both displays. The instrumented read-only file bridge, host worker and simulated telemetry are disclosed; exact production-menu qualification remains separate. This closes the missing combined offline gate. Physical QNX worker loader/logger/diagnostic self-checks still must precede freezing the installed HUD in a separately authorized session. New optional readings have original parked replies and offline validation, not moving-range qualification. The original review kit is preserved; the qualified candidate is a separate archive with the same production artifacts.

The owner reported dropout-and-return windows around4:50,5:18 and5:19 while the installed2.0.1 was still running. No new trip logs are available offline. A visible disappearance does not establish a process crash. Preserve surviving logs before restart or diagnostics and correlate ownership handoffs, RPM freshness, worker identities, pressure/gear faults and clock anchors. No package claim substitutes for that diagnosis.

No vehicle connection, deployment, restart, startup edit, firmware write or V4 modification occurred. Installed/public2.0.1 remains unchanged. The kit is ready for review; remaining gates are explicit, not silently counted as passes.

## Verified recovery

Engineering checkpoint `ff7c71028d9790edad4a7ba5ac68a271409a17a9` is pushed. The private combined recovery archive is31,965,836 bytes with SHA-256 `7b59794a58fec62234f4b169aefeaa44bd76f708a7ed6bbaf7e9de7f3873db4d`; a complete Drive download matched the archive and all12,147 manifest members. Sharing remains owner-only. Original input recoveries and the earlier review archive remain preserved. The new private candidate ZIP is774,086 bytes,60 files, SHA-256 `339fdd42ecb587884da5c911cbe07d4ddcbdd37b53b3697945abe65914b9298f`. It contains the same production worker/menu, the combined qualification and exact rollback. [Sanitized recovery record](evidence/public21-qualified-recovery-20261208.json). No private source/firmware or vehicle evidence was published in Git.
