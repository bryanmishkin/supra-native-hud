# Supra Performance HUD 2.1.1 — handoff recovery

This packages the exact repaired build already installed on the reference car. The owner reports two completed drives; the morning logs confirm automatic return after clean worker exits. **Intermittent row disappearances and boost dropouts remain under investigation. This is an improvement over2.1.0, not a claim of fault-free operation.**

- Retries temporary local handoff connection failures within the existing deadline, before any registration bytes are sent. It never replays a request with uncertain delivery.
- Preserves evidence of uncovered factory messages to diagnose a persistent inhibition.
- Retains the same cable-free metric worker, three layouts, native menus, colors, saved settings and permanent-startup design.
- Changes only the handoff library and supervisor. No binary rebuild, firmware modification, Ramp layout or new stabilization work is included.

Public2.1.1 = internal2.4.1 plus `handoff-20261209`. Reference target remains2026 GR Supra3.0 Premium6MT, NBTevo_T24081I, QNX6.5 ARM32. Other configurations require separate verification.

[Download2.1.1](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.1) · [Installation](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.1/docs/INSTALL-2.1.1.md) · [Upgrade](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.1/docs/UPGRADE-2.1.1.md)

The previous2.1.0 compiled release is withdrawn because it could remain inhibited following a handoff failure. Its source tag and private recovery remain. Existing repaired reference-car bytes already match2.1.1; no reinstall is needed.

The runtime manifest identifies the original worker/menu source separately from the later handoff repair. The release tag includes engineering history; it is not an instruction to rebuild all current source into these previously qualified binaries. See the compiled component source commits and file hashes in the package.
