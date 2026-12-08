# V2.3 persistence correction — prepared offline, 8 December 2026

The owner reports V2.3 did not return on the next run. This is consistent with the known missing persistent-enable token; it is not evidence that V2.3 binaries or menu installation failed. The agent did not finish the requested permanent installation before ending the car session. The owner's acceptance and request to finish should not have been presented as a successful installation wrap-up with only a one-boot trial remaining.

**The correction is prepared and tested offline, not applied to the vehicle.** No connection was opened after the owner requested disconnection. The existing exact V2.3 pair, menus, preferences, startup files, receiver firmware and V2.2 rollback require no replacement for this correction.

## Exact correction

`tools/v23_persistence_recovery.py` uses the already installed, pinned `supra-persistent-state-qnx commit` operation to save `SUPRA-PERSISTENT-1\n` in the release's `enabled` file. The native helper uses exclusive creation, checks for a consumed trial and absence of a disable marker, then flushes the file and filesystem. No new binary is uploaded, no activation file is silently removed, and no service or head unit is restarted.

The existing boot gate checks the persistent token before the one-boot token. A consumed trial alone cannot activate the next boot. Saving the persistent token does not retrofit the currently running factory processes; the next ordinary head-unit boot is still required for activation. Actual restart success remains separate from writing and reading back the token.

The recovery is specifically for a subsequent dormant boot. Fresh inspection requires:

- The exact selected V2.3 package manifests, all 15 installed identities, HMI/framework identities, complete production menu and exact staged V2.2 binary/menu rollback.
- Exact installed persistence-helper SHA-256 `18654d2f2e602236bdc0108cb4264abd517113e4d7460600a415aed9e3b6695a` and read-only menu storage.
- Exact consumed-trial token, no disabled/fault or armed token, and no unknown enabled token.
- No resident/worker process, live factory socket, readiness marker or unresolved trial-launch state.
- Both retained native gate decisions explicitly reporting `not-armed-or-enabled`, with the correct role and a numeric PID. Another decision is a different recovery case, not permission to erase state.

The operator must explicitly select acceptance of the already recorded trial. The owner confirmed startup/update and both visual factory returns. The machine radio acknowledgement remains unrecorded; this tool does not relabel it as a pass or modify any counter. This is a distinct, disclosed operator acceptance path. Runtime warning/factory arbitration, cleanup, admission, quarantine and disable behavior remain byte-for-byte unchanged. The generic upgrade acceptance logic is also unchanged.

If the persistent token already exists and matches exactly, inspection reports that state without writing or claiming runtime health. A dropped reply after successful native commit is recovered by exact readback. A partial or unexpected marker is preserved and refused rather than deleted or repaired automatically.

## Offline evidence

Nine focused tests pass: no-write inspection, required owner acceptance/exact identity, enable-only mutation, refusal of fault/pending/unknown state, refusal of running or unresolved state, refusal of another startup failure, lost-reply readback, partial-write preservation, and actual native helper execution.

The native-helper test compiles the existing `persistent_state.c` on the host with only its hard-coded release directory relocated into a private temporary directory. It verifies missing-trial/disabled refusal, successful durable marker creation, mode0600, exact content and exclusive-create refusal on repetition. This is host execution, not a new QNX build or head-unit execution.

The two existing persistent-package tests also pass, including the real boot-gate source exercised with an inert factory/supervisor: consumed trial does not activate the next boot, the exact enabled token does, and disable/preload checks remain effective. These host fixtures do not establish the vehicle's current state.

Receipts and source hashes are in `outputs/v23-persistence-recovery-20261208/`. The earlier car evidence and failed acceptance remain unchanged.

## Future connection

No car action is authorized by this preparation alone. At the next owner-authorized parked ENET connection, use the existing verified access workflow and preserve current activation/gate outputs. Run the new tool's inspection against the selected kit. If the documented dormant condition matches, its explicit `enable` operation saves and reads back the token through the installed helper. Do not reinstall, rearm a trial, clear a fault, repeat the extended acceptance session or automatically restart anything.

Offline plan, from the repository:

```sh
python3 tools/v23_persistence_recovery.py enable \
  --hud-kit ../../outputs/v23-layouts-20261208/release/hud-upgrade \
  --menu-package ../../outputs/v23-layouts-20261208/release/menu-upgrade
```

Actual execution additionally requires `--execute`, `--owner-accepted-recorded-trial`, an already verified `--ssh-socket`, and a new `--output` evidence directory. The tool does not establish its own network connection. After exact enable readback, report persistent activation saved separately from the owner's later normal restart result. If fresh state differs, stop at that specific difference; do not turn this into another generic installation or manufacture missing machine evidence.

## Verified recovery copy

Engineering commit `37a08821a39cb5c3ba83d39aad37fa1a5a5a553f` is pushed and matched against remote `v2-ux`. The [private offline recovery supplement](https://drive.google.com/file/d/1Xx_h0f8n5oLso8WzvNy3BYinZojee9_l/view) contains changed source/docs, test receipts, source hashes and an incremental Git bundle from `1a63c4b`. It is 54,656 bytes, SHA-256 `4d7e30e50653b40ec6a57a667f7a7e8dc6de6b8c974f29cbf68face5adc02fa6`. Local CRC/hashes, owner-only Drive metadata and a complete downloaded readback including all 15 payloads passed. This later receipt is outside the immutable supplement. The exact private V2.3 kit and previous vehicle evidence remain in their earlier verified archives. Recovery has not been applied to the vehicle.
