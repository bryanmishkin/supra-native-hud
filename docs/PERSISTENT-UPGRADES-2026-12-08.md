# Preserve permanent startup during HUD upgrades

**Later completed vehicle correction:** [permanent enable and one normal restart are now verified](V2-3-PERMANENT-2026-12-08.md). The preparation/trial statements below describe their earlier checkpoints. No reinstall was required, and the completed car session is disconnected.

The owner explicitly requires an already permanent HUD installation to remain permanent across normal upgrades. The old controller removed `enabled` during the binary swap, armed a one-boot trial, then required a later commit to recreate it. The V2.3 session ended without that final commit. This was an unfinished installation, not a missing native persistence capability.

## Corrected transaction

`tools/v2_upgrade.py` now preserves the exact live permanent token during `switch`. Its backup is still written, read back and flushed before replacement. The transaction's existing `disabled` marker prevents startup during every incomplete binary/menu operation, even though permanent enable remains present. Unknown binaries, activation tokens and fault markers remain refusal conditions.

The normal final phase is `activate`, not `arm`/`observe`/`commit`. It requires the exact staged candidate and rollback, exact installed candidate, matching saved/live permanent token and no pending trial. For V2.3 it additionally requires the complete production menu, exact menu rollback, HMI/framework identities and restored read-only menu storage. Only after these checks does it remove the exact transaction-owned inhibition. It never creates a missing permanent token or deletes an unknown fault. A retry after a lost reply verifies the completed state and flushes it again.

Successful activation leaves permanent startup in place **before** the owner's normal restart. The short read-only health check and separate owner-visible confirmation follow the restart; they are not a delayed mechanism for writing permanent enable. Runtime health, physical restart, visible output and drive reliability remain separate claims.

`arm` requires `--temporary-trial` (or `temporary_trial=True` in the API). An old unqualified arm invocation fails before target access or writes. Explicit trials retain their separate acceptance/commit rules; they are not the default upgrade. Normal rollback preserves an existing exact enabled file and recreates it only when restoring a verified prior state after an explicitly selected trial. It never overwrites an unknown token.

The companion menu must be restored before clearing inhibition during a combined rollback. The exact version checks, cooperative stop/cleanup, staged binary identities, menu transaction recovery and fault handling remain active. No receiver firmware, native startup configuration, HUD executable or menu executable is modified by this host-controller change. These operations still require one authorized installer; they are not a cross-process transaction-lock implementation.

## Offline validation scope

`tests/test_upgrade_permanent_startup.py` executes the production HUD and menu transaction classes with a disclosed filesystem model. It checks failures before and after every mutation in switch/activation and combined menu/HUD rollback, including lost successful replies. It verifies permanent enable never disappears, interrupted operations can be resumed or recognized as complete, unknown/fault state is preserved, and missing/changed menu/runtime/rollback or writable menu storage prevents activation.

A separate test uses the actual shell/file backend in private host directories. The enabled file retains the same inode, modification time, mode and bytes across replacement and repeated activation. The existing native-helper/boot-gate controls are also retained: valid permanent enable works across two fresh host RAM boots and does not override a fault. These are host tests, not vehicle execution or a model of QNX power-loss filesystem durability. No car connection is used.

The completed suite has339 passing unittest executions (including inherited version-contract repetitions), zero failures/errors. The new tests inject32 before/after failures across switch/activation and32 across combined menu/HUD rollback. The actual native-helper/fresh-boot tests and current correction tests also pass with the updated controller dependency. Evidence is retained in `outputs/v23-upgrade-startup-fix-20261208/`.

## Current V2.3 correction — no reinstall

The car's programs and menus are already V2.3. **Do not apply the full-upgrade sequence to fix this installation.** Use `tools/v23_persistence_recovery.py` and the private portable recovery kit. That narrowly scoped operation verifies the current dormant missing-enable condition, exact installed files/menu/rollback and no faults, then uses the existing native helper to save/read back permanent startup. It does not upload replacements or rearm a trial. After one owner-performed normal restart, `verify-running` checks health/progression without a five-minute acceptance gate.

All car work remains unapplied while the owner is away. The original release/previous recovery archives are immutable evidence and contain their historical controller snapshots. The current controller supplement and new recovery kit carry this correction; their hashes must not be represented as the old archive's hashes.

## Saved and verified

Engineering commit `ccf5371620cde8cc3b7bda218df0f99e3fddbfbf` is pushed and matched against remote `v2-ux`. The refreshed private correction is `outputs/v23-upgrade-startup-fix-20261208/recovery-kit`; its44 payloads pass the manifest SHA-256 checks. All three recovery phases run offline from an unrelated directory. The separate portable controller/menu plans also load, and missing explicit-trial consent or a missing required V2.3 menu package is refused before any connection.

The [private recovery archive](https://drive.google.com/file/d/1rM5D3jspJbPjdOnrg7kSe_wVOJk1H7pU/view?usp=drivesdk) is780,726 bytes, SHA-256 `94ba833044eead52a23243f6cb044478db57de80cbd14b82f9ceb7bbd74e7ce1`. It contains87 logical files/67 unique payloads: correction kit, controller supplement, source/tests, validation results and a verified incremental Git bundle fromc3ecbe9. Owner-only metadata, size/MD5 and a full downloaded readback passed, including ZIP CRC and every payload hash. This later receipt is outside the immutable archive. No target binary, installed menu, activation setting, firmware or V4 work changed.
