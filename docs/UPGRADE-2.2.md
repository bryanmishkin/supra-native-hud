# Upgrade to Supra Performance HUD 2.2

Public **2.2.0 = internal 2.4.6-rpm-display**. This release packages the already-installed application bytes; its public label does not require another install. Verify the runtime ZIP and member checksums using [the download instructions](INSTALL-2.2.md).

## Choose the correct baseline

| Current files | Required path |
| --- | --- |
| Exact internal 2.4.6 pair and organized My Vehicle menu | Already 2.2. No reinstall, setting reset or rearm. |
| Exact internal 2.4.5-recovery-menu | The qualified pair-only correction preserves the existing menu, all eight settings, handoff hook and permanent enable. |
| Public 2.1.1 or older | Prepare a combined worker/supervisor/menu transaction against the actual baseline. The 2.4.5-only correction will deliberately refuse this installation. |
| Unknown or locally modified files | Read and reconcile identities first; do not bypass the baseline contract. |

There is no new generic upgrade executable in the public runtime ZIP. The retained reference correction uses `tools/prepare_rpm_display_upgrade.py` and the packaged `tools/v2_upgrade.py` controller in the source tag, with private original inputs and a rehearsed exact rollback. Consult their actual help/source and the [qualified correction report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md). Those tools are baseline-specific, not instructions to feed every older release into the same kit.

## Preserve the installation

1. Copy surviving logs before a restart. Verify current application/menu hashes, activation, faults, storage and all saved preferences. Keep the old runtime/menu and configuration originals as exact rollback.
2. Qualify the staged matched pair and, if required, menu. Cooperatively stop the old HUD and verify cleanup before replacing its resources. Unknown faults or uncertain cleanup require investigation, not deletion of a marker.
3. Keep permanent enable throughout the inhibited transaction. Normal completion is permanent activation, not a one-boot arm with a forgotten later save. Replace only the components the matched manifest specifies.
4. Read back changed files, verify protected preferences and menu permissions, then verify one normal restart and advancing HUD state. Retain original evidence and rollback.

The three full dashboards retain their saved five-field choices when switching to Ramp or minimal views. Existing shift, tach and warning-color preferences stay intact. The additional minimal-view preferences have explicit defaults; absence is preserved where the transaction requires it. An upgrade must not reset a user's chosen view to make a test convenient.

## Rollback

Use the inverse of the matched transaction. For a combined menu/runtime rollback, restore the exact compatible menu before the old pair while inhibited. If rolling back to a build without styles 4–8, use the rehearsed preference compatibility mapping and retained prior style; do not leave an old worker with an unsupported selected view. Keep the newer settings snapshot for a future re-upgrade. The internal 2.4.5 rollback understands all eight styles and requires no style mapping.

The exact 11 December rollback is the previous 2.4.5 pair, not the publicly archived 2.1.1 download. Public 2.1.1 remains historical and does not replace your individual rollback. Do not install withdrawn 2.1.0/2.0.x as intermediate steps.

## Exact released identities

| Component | SHA-256 |
| --- | --- |
| Supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` |
| Worker | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` |
| My Vehicle menu library | `fecc51805e22c4e63b4977ca2439115ecec823371d546f0357f22ff8ab7d4d99` |
| Menu registration XML | `575e4ee8fb75f1f7a9ead6202399e1423b5532a86cf8c57694c938066b8636b3` |
| Preserved handoff hook | `e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676` |

The runtime manifest provides every remaining component hash and compiled-source identity. Publication makes no vehicle changes. [Release notes and limitations](RELEASE-2.2.md).
