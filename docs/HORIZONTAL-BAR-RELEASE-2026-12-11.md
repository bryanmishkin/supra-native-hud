# Horizontal bar + gear integrated into the current build — 11 December 2026

**Internal 2.4.7-horizontal / public 2.3.0-candidate is prepared for the normal guarded installation workflow.** It adds the approved Horizontal bar + gear view to the exact latest public 2.2.0 / internal 2.4.6-rpm-display baseline. The physical car remains on 2.2.0. No vehicle connection, installation, firmware change or public binary release occurred.

The new view is appended as style 9. Styles 1–8 retain their meanings, and the four-entry My Vehicle menu root is preserved. It uses the established 230 × 36 drawing region, existing gear artwork, detached shift square, shared brightness/colors and the same asynchronous gear scheduler as Shift cue + Ramp. Upgrade retains the currently saved view; select **My Vehicle → Performance HUD → View → Horizontal bar + gear** afterward.

## Integration and stability

The integration starts at `987c80b9877aba09aa59ff6a677f354fee5a7c84`, the verified current `v2-ux` head. Only the design changes from `fc446aabc78a4f9197b981a5a5f00522b4b58c29` and the native verification harness/report from `66fe3628428b3d5d09ab8e061ef4166d6c742832` were carried over. The earlier design branch's optional diagnostic-send-isolation experiment was not merged.

The supervisor is the exact installed binary. Nine critical worker/supervisor, RPM-feed, diagnostic-owner, recovery, raster entry-point and shift-trigger source files match the installed stability baseline byte for byte. The new layout only changes rendering, preference range, menu entries and assignment to the existing gear scheduler. It preserves fresh-cache acceptance, the narrow late-read recovery window, timestamp/stale-input handling, first-on flash, factory priority and uncertain-cleanup quarantine.

| Component | SHA-256 |
| --- | --- |
| Preserved supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` |
| Candidate worker | `2982e9fb110a8984c453f661d64c251dfcf37dd3d496c13e7779d1423a586ef8` |
| Exact current worker for rollback | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` |
| Production menu library | `353f65b261784359f1b6e3d8c88c15f8913cbdeb1bd51e68fd67a7f016895152` |
| Clean production menu XML | `a2bd4eb822df1f1d1c624b7df70870b7ff7066410819ecaac4509f6f9ec2468a` |

The retained QNX 6.5 SDK compiled the candidate without downloading or rebuilding the lab. The target worker, preserved supervisor and production menu passed static dependency/ABI checks against retained runtime libraries. Compilation and static checks do not constitute execution on the head unit.

## Verification

| Check | Result and scope |
| --- | --- |
| Renderer/menu regression | All 10 focused compile/run checks passed, including sanitized renderer/native callback tests. All 406 approved BGRA previews match exactly. |
| Native menu and receiver evidence reused | The prior native QNX menu/paired 008 receiver test covers selection, N/R/1–6/unavailable gear, cue enable/threshold/flash, colors, brightness and saved settings after process restarts; 2,534 complete-region matches and no pixels outside the region changed. Its assisted navigation and unsuccessful automation attempts remain disclosed. |
| Production resource correspondence | Production menu binary equals the previously qualified candidate. Both language ZIP entries contain exactly the 121 generated key/value pairs. Production XML differs from the native rehearsal only by removal of entry focus event 53. The instrumented rehearsal library is excluded from the kit. |
| RPM cache | 11 literal production-function boundary cases passed. |
| Display protocol parser | 14 production-parser socket-pair cases passed, including late partial replies, correlation errors, permanent loss and uncertain mutation/cleanup. |
| Horizontal worker controls | Six cases passed: clean yield/STOP during late read; lost, malformed, uncertain-write and factory-interference protection. |
| Horizontal supervisor/worker recovery | Ten matched real host-process cases passed: RPM loss, blocked send, old frame, repeated loss, uncertain cleanup, three late-read forms, factory admission and STOP during retry. |
| Diagnostics | Three original-layout regression cases and seven horizontal-layout cases passed. Horizontal cases include late/lost replies, unselected demand, factory priority, STOP, repeated loss and uncertain cleanup. No new request is issued on the abandoned transaction; fresh RPM continues independently. |
| Upgrade contracts/settings | 23 focused transaction tests passed, including exact identity refusal, changed-settings refusal, menu-first rollback, read-only protection, all baseline styles/absence and style-9 conversion. |
| Exact package interruption rehearsal | 128 before/after-write interruption cases passed: 66 with retained owner preferences and 62 with original style absent. Transactions execute against real host files; process health, stop, mount and target runtime are explicitly modeled. Fifteen preserved files, including the unchanged supervisor, startup/configuration files and enable token, retain bytes/inodes/mode/timestamps. Other saved preferences remain unchanged. |
| Final package | All checksum entries and ZIP bytes read back correctly. All 69 rehearsed operational/support files match the final kit; only its qualification attachment and checksum index were updated after rehearsals. Four standalone packaged CLI plans run outside the checkout without connecting. |

This is not a fresh full emulator run of the integrated target worker. It combines the existing native rendering/menu evidence with identical renderer outputs/resources, unchanged stability sources, and new production-feed host failure/recovery tests. The native proof used modeled telemetry, an instrumented menu and a host worker; it did not execute the target worker or measure optical latency.

## Retained failures

One horizontal diagnostic STOP test hit the supervisor's startup deadline before any diagnostic or display request. It quarantined with verified cleanup and zero resources. A separate fresh run passed that STOP case plus repeated-loss and uncertain-cleanup cases without production changes. The cause of the one startup delay was not established; it is not represented as an uninterrupted pass or evidence of a target-car fault.

Other unsuccessful harness invocations are retained: a wrong optional preview-reference directory; a parser build without the required `SUPRA_V22` feature flag; a text ZIP assertion that compared serialization order rather than unique key/value contents; and a request for a nonexistent historical test module. Corrected invocations passed, and none required changing production stability behavior.

## Installation and rollback

The private archive is `outputs/horizontal-bar-release-2026-12-11/upgrade-kit.zip` in the 2026-11-18 workspace: **969,806 bytes**, SHA-256 **`70aa26061cb28de7c202ba93e118c55b56bd9464fa53634604dc4de13eeca4bc`**. Its transaction manifest is `2ba0fb2a1d440b68373ed0d2e316faa7301c75af5afe2251e1165e6d5f099e24`. It contains the candidate, exact current rollback, matched menu transaction, support tools and qualification record. Private firmware/profile/runtime bytes remain outside public Git.

Follow the [prepared installation handoff](NEXT-HORIZONTAL-UPGRADE-2026-12-11.md). Fresh baseline/settings readback, staged target loader/self-checks and one normal iDrive restart remain required at actual installation. No extended trial, firmware flashing, receiver patching or startup change is added.

Rollback restores the original menu first, then the exact public 2.2.0 worker. If style 9 is selected, the transaction archives that choice and restores the captured pre-upgrade style or absence. If a supported style 1–8 is selected, it stays selected. All other latest settings and permanent enable are preserved. Unknown artifacts, snapshots, faults or styles are refused. Previous rollback archives remain intact.

[Sanitized evidence and exact identities](evidence/horizontal-release-20261211.json) · [Prior native emulator proof](HORIZONTAL-BAR-EMULATOR-2026-12-11.md). Raw logs, failed controls, target artifacts, private profiles and filesystem rehearsals are retained under the private output directory above.

Source integration commit: `9aea580150180a625da7c13feb471bb84d67ba53`. The private Drive recovery archive, including the exact package, failed attempts, prior native evidence and verified incremental source bundle, was downloaded and all **1,835** manifested members verified. Owner-only access was confirmed. [Recovery receipt](evidence/horizontal-private-recovery-20261211.json).
