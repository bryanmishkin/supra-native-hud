# Verified MULTI client preparation recovery — 4 December

Engineering commit: `14f05585fc3483febc7d8bffaa0bb1becd95a5f5`, pushed to `v2-ux`.

[Private Drive evidence archive](https://drive.google.com/file/d/17BkOYMuYJh6W3pXNxeY7NnakrcUxpl5_/view?usp=drivesdk):

- File: `supra-v3-multi-client-evidence-2026-12-04.zip`
- Bytes: `1025943`
- SHA256: `4b77ef6998e4ec723492cb69ead64183129bffc9df4ba47360aa0dc3c6fc98ce`
- MD5: `6f91b22aa59bedc7d117c016baf5977a`
- 96 mapped files,65 unique hash-addressed payloads; every size/hash verified after archive creation.
- Drive metadata readback matches size, SHA256 and MD5; permission readback lists only the existing owner.

Contains both native relay runs, the original failed independent audit and checker source, corrected capture/packet evidence, source snapshots, disposable emulator images, five host-only validation groups and final verification. The engineering source archive and verified Git bundle are included. Required Git base: `d55fd71b8dd9a7b91f831d058c79035b2a8c5964`.

This is an incremental recovery archive. Original eight boot sections, exact QEMU executable/board model sources and observer dependency are retained in the [preceding verified archive](V3-AGENT-NETWORK-BACKUP-2026-12-04.md), Drive ID `1JATsi8BcMV_rcqV_umYzTK6TKsjVQ8WW`, archive SHA256 `9fc58cdf632e4cc0df40bc22ad3c767a9fbbc3fcb2091ce9b2c2d63843aaad0f`. No giant firmware reacquisition is necessary. No vendor client, SDK licenses or credentials are included.

Restore into a new private workspace by validating the manifest's mapped payloads and preserving modes. Keep disposable/original firmware and raw evidence outside Git. This is not a vehicle deployment kit or portable licensed development environment.

[Measured result and limitation](V3-MULTI-CLIENT-2026-12-04.md): two distinct serialized inquiry windows reach the original bootloader agent; four replies return unchanged. A documented same-platform client candidate was found, but no usable client was acquired. No INDRT2 session, application load/start or V3 activation was demonstrated. V1/V2, V4 and the car remain unchanged.
