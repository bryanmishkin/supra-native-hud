# Verified external-agent evidence recovery — 4 December

Engineering commits: `26ec87c` and `dc95155770f4763dd8586c192e909a3baddaac5a`, pushed to `v2-ux`. Git bundle base: `0fd2ebff056445db937bfa2c58842526583d9430`.

[Private Drive evidence archive](https://drive.google.com/file/d/1JATsi8BcMV_rcqV_umYzTK6TKsjVQ8WW/view?usp=drivesdk)

- Size:10,619,626 bytes.
- SHA256:`9fc58cdf632e4cc0df40bc22ad3c767a9fbbc3fcb2091ce9b2c2d63843aaad0f`.
- MD5:`c10222930c05071e3b5920b8ea04106b`.
- 640 mapped files,352 unique payloads; all hashes and sizes verified locally.
- Drive readback matches size, MD5 and SHA256. Only owner permission was returned; no sharing permissions changed.

Contains the Git bundle/source archive, original inputs, complete boot-agent evidence including failed controls, exact observer/helper versions, packet captures, native configuration/publication observations, independent audits, bootloader layout verification and the owner-supplied RTI manual with its provenance. The existing QEMU executable, board-model sources and observer dependency are included as in the [previous recovery](V3-BOOT-AGENT-BACKUP-2026-12-04.md). This is not a portable emulator distribution, SDK installation or vehicle deployment kit. No SDK licenses or credentials were included.

Restore the hash-addressed manifest into a new private workspace, validate every size/hash, and preserve recorded modes. Keep original firmware and captured native state outside Git. Retained original package provenance and the preceding Git history remain available through the earlier recovery chain; no giant archive download is required.

[Measured outcome](V3-AGENT-EXTERNAL-CONTRACT-2026-12-04.md): ordinary modeled DHCP makes the original development agent externally reachable in the disclosed emulator. Two native replies and the actual address-publication caller are verified. Exact metadata contains a2 MiB download-region reservation. Executable admission, startup, normal graphics integration, physical activation and V3 deployment remain unproved.
