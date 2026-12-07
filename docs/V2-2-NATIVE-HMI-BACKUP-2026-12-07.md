# Native head-unit testing — verified recovery

Engineering commit `9ad0b05c03902a1a4e390c3dedcd8ab7f38b556c` is pushed to `origin/v2-ux`, with remote readback matching. Base checkpoint: `045d73adcff43367d0317f380ee10f75d5e4e1c3`.

[Private recovery index](https://drive.google.com/file/d/1XXVM4KDMM67fa_tNgG7FRBKViVWKG_4W/view) lists the exact order, sizes and hashes for three archive parts:

| Part | Bytes | SHA-256 |
| --- | ---: | --- |
| [001](https://drive.google.com/file/d/1BONA8BWGm5RR79YACWt1c2oFFyPL4wwe/view) | 83,886,080 | `a75faadb18cf0ee52c49943926758421c13c5a022cb84f0f0e9cd0851e44b19d` |
| [002](https://drive.google.com/file/d/1Y9W7bo0qf2J_eNt-CN7quZNvFWmJfN5E/view) | 83,886,080 | `5035cf7d2125f726a09a26336e59ca12445baa4fad5aa769242eee4e8363938b` |
| [003](https://drive.google.com/file/d/1mp9EuamdJntWGgRBdgEZdO-VoGD2gNqU/view) | 60,150,877 | `f3e3868685b2bc8f18b60101c32b18439799a95b6550da87f5cbbf2de57e39a3` |

Concatenation produces `Supra-V22-Native-Head-Unit-2026-12-07-private.zip`, 227,923,037 bytes, SHA-256 `8945c16feb2a59e8d75144970df443305de4c08ced7eef231ce163b1c76f2c3d`. The connector refused the initial single upload before invocation because it exceeded its100MiB transfer limit; splitting preserved the exact original ZIP bytes.

All parts were freshly downloaded, individually hashed, reassembled and checked against the original ZIP hash. ZIP CRC and all8,182 distinct payload hashes passed, covering35,973 mapped files. Sixteen symlink descriptions are retained. Metadata confirms expected parent, size/MD5 and owner-only permissions. The recovery index's1642-byte size/MD5 also matches; no sharing change was made.

The private archive includes the actual staged native runtime and boot image used in these runs; original and modified emulator copies/manifests; QEMU/ANGLE/translator executables; plugin builds and failed build controls; native serial/OTF, shader inputs/native-finalizer outputs;18 actual page-rehearsal frames; original incomplete graphics captures; source archive and incremental Git bundle. Earlier browser rehearsal is preserved explicitly as host-only evidence. No firmware bytes or raw private inputs entered Git.

Excluded: licensed SDK/image/license material, host system and Codex graphics libraries, original giant firmware packages/full extraction, duplicate packed root files, compilation intermediates and shared guest RAM. Reproduction needs the recorded local dependencies and path relocation. This is not a standalone virtual appliance. Restore into a NEW PRIVATE offline workspace, verify every manifest entry, and never automatically deploy or execute restored files. The incremental Git bundle requires the stated base. This later receipt commit is not retroactively included in the archive.

Local receipts: `outputs/v22-native-hmi-backup-20261207/`. [Native test result](V2-2-NATIVE-HMI-EMULATION-2026-12-07.md): real loading and focus delivery, corrected image-package rejection, but incomplete graphics and untested native actions/persistence. **Not an install-ready menu.** Installed repaired V2.1 and the V2.2 HUD worker candidate remain unchanged.
