# Ramp upgrade and rollback against the installed handoff repair

Ramp is repackaged against the repaired reference-car build. Upgrade and rollback passed offline with the actual package artifacts and the owner's retained settings. The car, installed files, settings and startup state were not accessed or changed this turn. Deployment remains on hold pending stability evidence and a separately authorized session.

## Exact baseline and package

The baseline is public 2.1.0/internal 2.4.1 plus `handoff-20261209`, installed in the [9 December repair](HANDOFF-REPAIR-INSTALLED-2026-12-09.md). The candidate is internal `2.4.2-ramp`; it is not a new public release. The prior Ramp archive assumed the pre-repair supervisor/hook and is retained only as history and a negative control.

| Component | Candidate / rollback contract |
| --- | --- |
| Repaired supervisor | `29e7e82a480877ef97478612d4db302c1705b4d7266a65be8e81fda355b3a6cf` in both directions; never replaced |
| Repaired handoff library | `e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676` in both directions; never replaced |
| Ramp worker | `a263da70d22038c13fa303006c5b3ce6eb1963e76efffaac3269b6a9a4c24786` |
| Repaired-baseline rollback worker | `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488` |
| Ramp menu library | `20f4bb702ab993013b99b1c1afe8b1394ec5e0586cac67429c2e97528f002b3d` |
| Rollback menu library | `00106ef7ed7999c6b5cc3683eabec4a72f1715927b2868e9b6e44c327c79bbce` |

The private package is `outputs/ramp-handoff-upgrade-20261210/upgrade-kit.zip`, 849,325 bytes, SHA-256 `e15e7597c84b66fb6d9339a38a4879ab172693275fb9d095277599f596f2e470`. Its full identity and all five menu-file hashes are pinned in [NEXT-DEPLOYMENT.json](NEXT-DEPLOYMENT.json) and [sanitized evidence](evidence/ramp-handoff-upgrade-20261210.json). Do not publish the package: it contains private recovery/profile/configuration inputs.

## Implementation and provenance

`prepare_ramp_upgrade.py` now requires the exact installed handoff-repair kit in addition to the factory-correction kit. It verifies the original and repaired artifacts, selects the repaired pair for both baseline/candidate inventories, and declares the revision and protected hashes. The controller rejects unknown revisions, falsely relabeled manifests and old/mixed repair bytes. The released 2.1 contract remains immutable.

The Ramp worker and menu are the exact previously qualified binaries; they were not rebuilt. Their 67 compiled-source identities are checked against original commit `e1bcb53e2919564aad46832c80825136f9d99f38`, rather than attributing them to today's changed source tree. The later handoff repair is independently pinned and audited. The first preparation attempt selected an older intermediate Ramp worker and was rejected by the exact-hash check before producing a kit; its command and failure are retained privately. The final preparation uses the previously qualified final worker.

Target ELF/dependency/import checks passed for the supervisor, worker, menu library and handoff library against retained target libraries. These are static checks, not new head-unit execution. Prior [native menu and complete receiver-frame evidence](RAMP-LAYOUT-2026-12-09.md) was reused: native selection/reopening passed, with six distinct matched steady frames and eight flashing frames and exact restoration of both displays. Those observations were not rerun or presented as a new combined target-runtime test.

## Offline qualification

| Check | Result |
| --- | --- |
| Controller, settings, permanent-startup and earlier-upgrade regression tests | 50 passed |
| Exact Ramp artifact guards and menu transaction tests | 24 passed |
| Interrupted actual-package upgrade | 30 before/after mutation cases recovered |
| Interrupted actual-package rollback | 36 before/after mutation cases recovered |
| Repaired supervisor/hook and unchanged baseline files | 15 original paths, including permanent `enabled`, checked for identical bytes, inode, mtime and mode at every transaction mutation |
| Old supervisor or old hook in installed state | Both rejected before writes |
| Packaged controller independence | Four offline CLI plans passed outside checkout with `PYTHONPATH` and `PYTHONHOME` removed |
| Package integrity | All checksum entries passed; all 66 ZIP members read back byte-for-byte; packaged tools match current source |

The rehearsal uses real host filesystem operations, actual pinned binaries/menu files and production transaction/settings code. It starts from all seven preferences retained in the last logs-first collection, with their saved-output hashes verified. This is an offline replay, not a fresh installed-settings read.

Upgrade preserves those preferences exactly and does not select Ramp. Rollback tests also make later owner changes to color, threshold, shift enable and metric/warning settings, then select Ramp. Only the unsupported Ramp style returns to the captured compatible layout; the later changes remain. Existing tests also cover absent preferences and rejected incomplete/unknown state. The menu is restored before the worker. Permanent `enabled` is never removed or rewritten, and no one-boot `armed` token is introduced.

Process stop/health, runtime-library matching during the transaction, and target mount responses are disclosed modeled boundaries. The host interruption rehearsal is not a QNX power-loss, service-restart, loader or driving test. It does not establish road reliability or eliminate all handoff failures.

## Next authorized connection

Use [the reviewed plan](NEXT-RAMP-UPGRADE.md), beginning with surviving logs and the repaired baseline check. Fresh health/fault state and unchanged settings must be verified; no fault is cleared to force installation. The repair's post-restart machine check and road stability remain outstanding. A future Ramp session must separately authorize deployment, verify target loading and one ordinary owner restart, and confirm retained settings and normal return. No further long trial is implied by this offline packaging task.

Implementation, sanitized reports and artifact identities are saved in Git; the kit, retained settings, original test outputs, failed preparation and recovery material are private. The [verified recovery receipt](evidence/ramp-handoff-recovery-20261210.json) records the remote engineering checkpoint and complete downloaded Drive readback: 192 archive members, each checked against its saved hash. Drive visibility is owner-only. These recovery checks are separate from the engineering results.
