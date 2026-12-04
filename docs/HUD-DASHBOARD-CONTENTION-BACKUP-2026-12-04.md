# Dashboard contention correction — verified recovery

## Bounded follow-up review

Review engineering commit `7c0d74a164028afadd548886ff9094813a72c9e9` is pushed to `origin/v2-ux`; remote readback matches. The adapter itself is unchanged. Compiled ARM contention schedules pass again with identical events, and independent paired-evidence/warning analyses reproduce the original results. The analyzers can now save exclusive review outputs without changing original acceptance files.

[Private review archive](https://drive.google.com/file/d/1FwQ4QMvgLWK4be8s1ROw1qYONSJ5zpek/view?usp=drivesdk): **156,081 bytes**, 32 mapped files / 30 unique payloads, all verified by size and SHA256. Archive SHA256 `09023f8ffec0c64cc67c210d42ed9a96858d73ac8156f0da7e7477ef2538fd59`; Drive readback MD5 `40616697fe3bc3459989b2058e2a77fd` matches locally. Parent and owner-only returned permissions verified. Contains review source, incremental Git bundle from `cce23d0fcc4b248afe4c2ee30af44dba920bcc50`, actual re-executed schedules, provenance checks, failed setup/packaging attempts, overwrite controls, exact warning-return upload/state/screenshot and complete-display baseline/cleanup images. The complete original paired run and firmware dependencies remain in the archive below.

Local receipts: `outputs/v3-dashboard-contention-review-2026-12-04/`. Unrelated unpublished activation research remains preserved in place and is outside this bounded review. No physical activation capability or vehicle-ready package is claimed.

## Original correction and paired experiment

Engineering commit `d05db6e3b5ce9f60c0fa3245b057098bccfb551b` is pushed to `origin/v2-ux`; remote readback matched. Required incremental Git base: `c685d70b0a0199e4c558ff18c7879dea495f4230`. See the [measured correction and physical activation requirements](HUD-DASHBOARD-CONTENTION-2026-12-04.md).

[Private Drive evidence archive](https://drive.google.com/file/d/1bS1tCYKoOLgvx6meHGq4A_MRv35HWQuG/view): **96,401,840 bytes**.

- SHA256: `7e5aa58c6c20d92879f8d801376ed770d527715d8e967c308e2c16cda4f3456b`.
- Drive readback MD5: `f20f3e801558a6bdaa71ae89c6524c32`, equal to the local archive.
- All **3,240 mapped files / 973 unique payloads** verified locally by size and SHA256.
- Drive readback matches the exact size, checksum and project folder; returned permissions contain only the owner.

The archive retains both new component builds, original-bug controls, all scheduled interleavings and final native states, exact prior component, actual dashboard sender inputs, raw external requests/replies, paired native screenshots/state, warning-return pixel analysis, recorded warning stimulus/control provenance, emulated peripheral streams, original-input identities, private patch manifests, engineering source and a verified incremental Git bundle. Failed and intermediate test artifacts remain alongside final acceptance.

The manifest explicitly excludes 32 redundant bulk emulator input/working-storage files. Pinned original firmware and emulator tooling remain dependencies in the existing [verified external-dashboard recovery chain](HUD-EXTERNAL-DASHBOARD-BACKUP-2026-12-04.md). Modified application copies are reproducible from original identities and private byte manifests. No SDK installation, license files or credentials are included. This is not a vehicle package.

Restore only into a new private workspace. Validate each `payload/<sha256>` against `MANIFEST.json` before restoring its workspace-relative path. Do not restore to vehicle paths or put firmware/profile/capture bytes in Git.

Local packaging and readback: `outputs/v3-dashboard-contention-backup-2026-12-04/`. Native evidence: `outputs/v3-dashboard-contention-2026-12-04/`. Original inputs, installed V1/V2, the V2 installation kit, V4 and the car remain unchanged.
