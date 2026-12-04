# External dashboard — verified recovery

Engineering commit `4ac31388a0b8d4e34e71a2407693c551dfd41374` is pushed to `origin/v2-ux`; remote readback matched. Required Git base: `e0609983e58a19a86bc46aad9e982ff02eb72d78`. See the [measured result and deployment limits](HUD-EXTERNAL-DASHBOARD-2026-12-04.md).

| Private archive | Bytes | SHA256 |
|---|---:|---|
| [Drive part1](https://drive.google.com/file/d/1FnA2lkNi4AGgJpicfX6WKQN0FUVkZgFk/view) |77,666,074 |`6e55d0b58a7fb90bc69b56d89e875d5a178374476fb971e73d4a44114c268215` |
| [Drive part2](https://drive.google.com/file/d/1aiZTcTtQrfM-uL9_nnKZUlRkwLJ4xiCe/view) |54,143,412 |`aec629e418231511e6ebb76f59639f59364dcd87c4af7d76c562f54fbe519fd7` |

All6,393 mapped files /2,698 unique payloads were checked locally for size and SHA256. Each part has its own mapped-file manifest plus the complete manifest. Drive metadata readback matches both exact sizes and MD5 values (`22566c2f8b9c2fa05cefd36fbe19ea53`, `bccd4f96e8ff01ae5364281d69e9e9e4`); returned permissions contain only the owner. The complete local archive exceeded the connector's100MiB limit, so it was divided into two independently verified ZIPs before upload.

Contents include all builds and failed runsA–F, successful serial runsG/H, exact B00E request/reply bytes, actual screenshots/sequence, read-only native observations, full-display comparisons, source ownership/disassembly evidence, raw emulated peripheral streams and warning-control provenance, compiled negative controls, target-worker build/source/static audit, host shift-phase/regression results, original-input identities, patch manifests, engineering source archive and a verified incremental Git bundle.

Duplicate bulk emulator firmware/working storage is excluded; original exact008 inputs and emulator tools remain dependencies in the existing verified recovery chain linked by the source reports. The new manifest explicitly inventories exclusions. Modified images are reproducible from the pinned original inputs and byte-exact private patch manifests. No SDK installation, licenses or credentials are included. This archive is not a standalone vehicle package.

Restore only into a **new private workspace**. Validate every `payload/<sha256>` against the part manifest before restoring its workspace-relative path. Both parts are needed for the complete evidence set. Do not restore to vehicle paths or add firmware/profile/binary/capture bytes to Git.

Local packaging, split verification and Drive readback: `outputs/v3-external-dashboard-backup-2026-12-04/`. Actual dashboard GIF and PNGs: `outputs/v3-external-dashboard-2026-12-03/presentation/`. The car, original firmware, installed V1/V2, existing install kit and V4 remain unchanged.
