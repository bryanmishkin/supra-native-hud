# Stock VFS service and mount configuration

No externally accessible VFS server or named-package delivery contract was identified. The new evidence narrows the stock configuration without substituting a host filesystem or repeating the failed fopen test.

## Client versus provider

A hash-recorded scan of every decoded exact008 component finds the exact `__ghs_VFSClientConnection` name only in the main and secondary application images, at virtual addresses `0x1d978` and `0x213e0`. These identified paths acquire a service; neither establishes a provider registration. Compressed/duplicated flash string fragments are not additional executable services.

Main acquisition `0x1d642` uses OS resource lookup `0x3a498c` and the cache at `0xd1844c`; an empty cache after its bounded retry path returns `0xd1`. Only successful acquisition reaches connection setup `0x1d1fa`, which negotiates memory pages. Generic OS IPC is not an Ethernet interface. The module labeled **File System Client** initializes local callbacks and synchronization through `0x1da34`; that is not evidence it starts a server.

## New native mount-list test

The main mount routine uses fixed table `0xc56178`, in original main code/RO bytes at offset `0xc46178`. The secondary uses fixed table `0x3d214`, in its original code/RO bytes at offset `0x2d214`. Both begin with a null pointer.

`verify_mount_tables.py` executes the original table-selection instructions, with no OS or filesystem substitutions. Main `0x1eac2` reaches unsupported-filesystem branch `0x1eb28`; secondary `0x2252a` reaches `0x22590`. Each takes five instructions. Execution stops before error logging. This establishes empty linked encoder lists, not absence of an already mounted filesystem or every possible runtime writer.

A bounded constant-reference scan finds the reader for each table and no additional direct reference. Computed aliases and indirect writers are not exhaustively covered.

## Initialized environment and SD lead

The [paired stock environment observation](HUD-STOCK-SERVICE-ENVIRONMENT-2026-12-02.md) confirms main table `0xc56178 = 0` and cached VFS handle `0xd1844c = 0` after initialization. SD controller count is **1**, its descriptor is enabled, and its device pointer is `0x408e7670`. The SD controller is not omitted from this emulator state.

SD boot initializer `0x40815310` walks configured controllers and calls `0x40815140`, which validates device callbacks and creates I/O tasks/events; task entry is `0x40814ca0`. No VFS registration follows from that immediate initialization sequence. No test with fabricated zero controller state was used.

The kernel contains an automounter warning and adjacent `/sdc`, `msdos`, and `SDCardDev:a` strings. Their RO-segment mapping is corroborated by native assertion references to the same segment. However, no concrete producer of those automounter strings was recovered by bounded literal/MOVW/ADR searches. Missing direct references do not establish that a string is dead; its existence likewise does not establish an active mount service. There is presently no identified stock server entry, registration, mount configuration and external content producer to restore.

## Evidence and reproduction

Private evidence: `outputs/v3-vfs-stock-service-2026-12-02/` contains the component inventory, exact native traces, mapping evidence and detailed report. Source: `tools/emulator_picture_selection_008/vfs-stock-service/`.

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/vfs-stock-service/inventory.py --decoded outputs/hud-external-command-2026-11-30/decoded008 --out /absolute/new-inventory.json
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/vfs-stock-service/verify_mount_tables.py --decoded outputs/hud-external-command-2026-11-30/decoded008 --out /absolute/new-mount-test.json
```

A host-side VFS implementation would be a substitution and would not meet stock-service restoration or external artwork admission. No physical receiver, installed V1/V2, original firmware or asset was changed. No claim of universal impossibility is made.

## Head-unit Map DXS destination ownership

A separate producer investigation identified Map DXS output paths `/mnt/share/nav/<session>.kmz`. The retained **actual mount table** resolves `/mnt/share` to `/net/hu-omap.nbtevo/dev/hd0t178`, filesystem type `qnx6` (`nav-mounts.txt`, line 7). The same capture identifies the running platform as QNX `hu-omap` on OMAP5432; its process table includes the head-unit AHCI block driver and NavigationBasic, NavigationFully and NavNBTEvoController using `/mnt/share/nav` configuration paths.

This is evidence of a head-unit-backed disk path, not a receiver filesystem share. The word “share” does not bridge it to `__ghs_VFSClientConnection`. Separate forwarding after Map DXS processing is not excluded, but needs its own producer/transport evidence. Downloading a KMZ to this path does not establish receiver named-package registration.

Private hash-pinned extracts: `outputs/v3-vfs-stock-service-2026-12-02/hu-share-mount.json`, drawn only from retained 16 November captures. No current car connection, mount operation, file transfer or receiver change was performed.
