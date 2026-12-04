# Installed V2 and fresh diagnostics — verified recovery

Engineering commit `c6673a5b979c079001469004902f1f3fe5b97cc7` is pushed to `origin/v2-ux`; remote readback matched. Base checkpoint: `f7fde31e5ef62ab3a74f4fcc8cde1555cbcc698f`. See [installation and collection results](V2-INSTALLED-2026-12-04.md).

| Private Drive archive | Bytes | SHA256 |
|---|---:|---|
| [Installed acceptance, diagnostics and correct video](https://drive.google.com/file/d/17QivxVkuXBVtDz5GyAz7FrfzcfOgc5MI/view) | 71,471,280 | `16cc467f9908a72475bad954c02f4f2614b919c1f6a802f8b878807833f6e3dc` |
| [Corrected portable installation/recovery kit](https://drive.google.com/file/d/1rcIMgDQWl2vgU6Vfv68NSQAzGd3bmKj7/view) | 566,825 | `d1de4ff3adcf7a6fd2a83815c7bcabf423b0591c72d1eb90d894cfa545ea9611` |

Both Drive readbacks match local size, SHA256, MD5, expected parent and owner-only returned permissions. No sharing change was made. Every archive member was verified locally: 1,379 mapped files / 268 unique payloads in the evidence archive; 28 checksum-listed files in the corrected portable kit. MD5 values are `b21bb8cc62fbcc719dc2981a64b1613e` and `330b416baae3f41771f7ba21b21a4b2b` respectively.

The evidence includes original failed installation controls, exact two-binary transaction/readbacks, retained V1 rollback, matched sync utility/audit, original and corrected controller snapshots, 29 passing upgrade tests, owner handoff/restart observations, native stability and gear journals, fresh read-only diagnostics with hashes, correct original `IMG_2352.MOV` and labeled frame/metadata derivatives. The incorrect earlier video is excluded. Source archive and verified incremental Git bundle are included; the bundle requires the base checkpoint above. Previous build/emulator dependencies remain in the [earlier recovery chain](V2-INSTALL-BACKUP-2026-12-04.md).

Recover into a new private local directory using `MANIFEST.json` paths, lengths, SHA256 and modes; do not restore directly to vehicle paths. The portable ZIP extracts under `release/`. Its checksum manifest and shipped controller were checked against the committed implementation. Original firmware/profile/log/video bytes stay outside Git. Local connection-launch scripts, Python caches, SDK images, license material and credentials are excluded.

Private local recovery directory: `outputs/v2-installed-backup-2026-12-04/`. The diagnostic originals also remain under `outputs/supra-readonly-2026-12-04-141534/`.

V2 is persistently installed; final post-commit restart is owner-confirmed. Machine health was verified before that restart, not afterward. Missing absolute loaded-library paths, supplementary groups, original SocketIPC traffic and exact video timing remain explicitly qualified in the report. No further vehicle action was used to prepare this backup.
