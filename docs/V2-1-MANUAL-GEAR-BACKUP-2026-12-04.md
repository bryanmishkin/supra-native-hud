# V2.1 native gear evidence — verified recovery

Engineering commit `aa077502ffd377f089b1fa4be61ba9a64f046278` is pushed to `origin/v2-ux`; remote readback matched. See [the source findings and remaining head-unit question](V2-1-MANUAL-GEAR-SOURCE-2026-12-04.md).

[Private evidence archive](https://drive.google.com/file/d/160o6uCnnG6Pmbi5meM-gU8aRke0BVvl9/view?usp=drivesdk):32,496,827 bytes; SHA256 `332db2f7f6e36f6de0cd61f847eca5e19eee67196fbbfe6d03b5f11de507e916`; MD5 `efc9c690c567496219d032e66bd57381`.

All76 mapped files /68 unique payloads were verified locally. Drive readback matches size, SHA256, MD5 and the existing private parent; returned permissions contain the owner only. No sharing change was made.

Included: original pinned FP/GP images and initialized snapshot, captured HMI and scalar runtime library, original fresh startup PCAP, held-gear journals, native source/decoder results, retained rejected controls, targeted disassembly, separate target binary/build/audit, host test binary/validation record, full source archive and incremental Git bundle. SDK/license material, credentials and local vehicle-connection launch scripts are excluded. Earlier installation/video evidence remains in the [installed V2 recovery chain](V2-INSTALLED-BACKUP-2026-12-04.md).

Reconstruct `MANIFEST.json` paths into a new private local directory using the content-addressed payloads; verify length, SHA256 and modes. Do not restore directly to vehicle paths. The full source archive is standalone; the incremental bundle requires `85e9d06f62581be6e6d35a96e68b129840fa2a04`. Local package, manifest, verification and Drive receipt: `outputs/v2-1-manual-gear-backup-2026-12-04/`.

Installed V2 and its disabled gear mapping remain unchanged. No car connection, target execution or newly validated live manual-gear mapping is claimed.
