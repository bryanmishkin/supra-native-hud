# Receiver queue-recipient recovery receipt

Engineering `b70fe7f38ac9292a3e01a184e4cd8d62b45928bc` is pushed to `origin/v2-ux`; remote readback matched. Base: `eedc79b85345ebad9af9d3288f24cb3608f7037f`. [Result and execution limits](V3-RECEIVER-QUEUE-2026-12-03.md).

[Verified private recovery archive on Drive](https://drive.google.com/file/d/1FLiYfD21XgN8fUwposyzxH6lpSFvJuh3/view?usp=drivesdk)

- Size: **9,635,307 bytes**.
- SHA-256: `f97f80ead539c015b795b0d3214c24b3a2cb570f918311b24650a831f519b284`.
- MD5: `7daf84d7806cd22f542a808dddb193de`.
- **35 mapped files / 35 unique payloads**; every length and SHA-256 verified locally. Drive metadata readback matches size and MD5.

Includes exact private GP firmware and physical RAM snapshot, capture metadata/source, previous descriptor inventory, queue caller/table/owner readouts, both native runs, negative controls, evidence-overwrite refusal, preservation/provenance records, source/docs and incremental Git bundle. Earlier evidence and the incomplete Track A probe remain recoverable through the included [previous receipt](V3-REGISTRY-ADAPTER-BACKUP-2026-12-03.md); they are not duplicated wholesale.

Extract into a **new** directory. Verify `MANIFEST.json` lengths and SHA-256 before mapping each `payload/<sha256>` into a separate workspace. The Git bundle requires the base above. Do not restore anything to vehicle paths. Firmware, snapshots and original captures remain outside Git. No giant archive, SDK license material or credentials are included.

Accepted final run: `native-run-02.json`. Native constructors, service registration and callback selection execute; allocator, OS mutex and queue boundaries are modeled. The saved physical heap pointers are not repaired with a guessed offset. Two synthetic text updates reach B011's existing cache; execution stops before notification delivery/rendering. The overlength control stops at its rejection branch before logging/unlock. No new drawing provider, external artwork admission or full408×132 output is claimed.

All ten prior early-capture/application preservation hashes match. V1/V2, V4, original inputs and the car are unchanged. Track A remains partial; startup-capture engineering stayed paused. Local archive, full manifest and verification records: `outputs/v3-receiver-queue-backup-2026-12-03/`.
