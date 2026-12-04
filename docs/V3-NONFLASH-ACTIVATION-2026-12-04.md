# Non-flashing activation: initialized namespace and actual loader comparison

Saved: [verified GitHub and private Drive recovery](V3-NONFLASH-ACTIVATION-BACKUP-2026-12-04.md).

**No supported non-flashing activation route for the dashboard adapter is established.** The new evidence identifies the actual owner of the registered graphics connection and a real dynamic-loader implementation in retained BMW Mid firmware. Supra's tested configuration does not instantiate that loader. This closes those specific activation leads; it does not prove every undocumented vendor interface absent.

The externally fed dashboard and its corrected cleanup remain working modified-emulator results. This investigation did not change the adapter, installed V1/V2, the V2 kit, V4, the physical car or original firmware. It preserved newer review commits and the earlier unpublished namespace work.

## Initialized Supra namespace

A fresh isolated Supra008 paired boot reached the normal application loop after approximately95 seconds. The observer temporarily stopped the emulator, removed its instruction breakpoint, read the native ResourceManager tables and descriptors, then detached. It made no injected calls or memory/register writes. Existing emulator compatibility adaptations remain; this is not physical-receiver observation.

The actual manager at `0x40b03e08` points to1024 hash buckets at `0x408f2be0` and500 records of300 bytes at `0x408f3be0`. These locations are supplied by the original constructor, not guessed heap objects. Traversal validates chain bounds, sentinel500, no cycles and no duplicate ownership. Exactly103 occupied records were captured.

Original native lookup `0x4080025e`, hash `0x4080023c` and native string comparison execute against this snapshot. All103 names resolve to their exact record and bucket without modeled native calls. Writes are confined to fixture scratch; captured tables remain unchanged. Exact probes yield:

| Name | Native lookup result | Interpretation |
| --- | --- | --- |
| `GCSConnection` | Registered, record101 | Actual local graphics service; owner traced below. |
| `loader_pages` | No record, bucket771 | No registration in this initialized snapshot. |
| `__LoaderConnection` | No record, bucket798 | The concrete Mid loader's name is absent here. |
| `__ghs_VFSClientConnection` | No record, bucket510 | No VFS registration in this snapshot. |

The other entries describe device/register/memory resources and the two TCP/IP connections. This is OS namespace coverage, distinct from the previously audited six application services. It is **one initialized emulator window**, not transient startup history, physical service absence, or an audit of every possible unnamed endpoint.

An initial lookup replay reused CPU execution context between independent calls and produced a mismatch. Trace controls and clean-context replay resolved it; every independent lookup now restores its initial CPU context. Failed source, logs and traces are preserved. That harness failure is not classified as a receiver rejection.

## What the graphics connection actually supplies

The original Supra boot table binds `GALcore 4.6.9.9754` to initializer `0x40839ee1`. Its task-creation sequence supplies server entry `0x40839b63`. Native execution of that server prefix reaches name registration `0x408af0dc` with the literal `GCSConnection` and the connection produced by its own setup call. Local connection creation, synchronization and namespace removal are disclosed OS boundaries; the fixture stops at registration. The separately captured initialized namespace establishes that the name really exists in the paired runtime.

Static caller/processor evidence also shows:

- Application client `0xb7abc` resolves `GCSConnection` via its local INTEGRITY resolver and sends through local IPC `0x3a247c`.
- The server creates per-client tasks at `0x40839a0f`; their incoming command processing calls `0x408396c0`.
- That processor checks control values `0x7530`/`0x7531` and168-byte input/output command structures, then routes graphics operations to driver dispatchers `0x408417ea` or `0x408486a2`.

These are local GPU-driver operations. No externally reachable executable-admission handler, application-module constructor or HUD callback-registration contract was recovered from this path. Full driver-dispatch semantics were not exhaustively executed. The service can be useful to code **already admitted inside the receiver**, but its presence does not supply that admission or access to TestBmp's existing scene objects. No malformed-command or unintended-execution route was pursued.

## Real Mid dynamic-loader contrast

The retained exact3318 `005_012_002` RAM-layout image (SHA256 `9cd48479fd3f7d008252000c5dcb4b39c5f07f3457b53c2b0a8747cf46b30b7e`) contains a different, concrete boot configuration. Its module table at `0x400df37c` has a `Dynamic Loader` descriptor at `0x400e05c4`, initializer `0x4001aa48`, with Resource Manager as its dependency.

Original initializer execution constructs `LoaderTask`, entry `0x4001fd00`, with a4096-byte stack and a configured range of `0x40da9500`–`0x40f29500`. OS task/property operations are disclosed models; this does not actually launch a process. Separately executing that original task prefix reaches both `loader_pages` and `__LoaderConnection` registration calls. The first registration returns modeled success to reach the second; no real loader server, network delivery or program acceptance is claimed.

| Exact retained configuration | Supra008 | Mid005_012_002 |
| --- | --- | --- |
| Boot module named Dynamic Loader | Absent from10-entry table | Present in9-entry table |
| Native loader task constructor | Not established | `LoaderTask` at `0x4001fd00` |
| `.download` extent | 0 bytes | 1,572,864 bytes |
| `.loadertext` extent | 0 bytes | 0 bytes |
| `.mr_rwe__download` extent | 0 bytes | 0 bytes |
| Concrete loader registrations | Absent in103-entry Supra snapshot | Original task reaches both registration calls with disclosed OS models |

This comparison corrects an inference risk: **zero `.loadertext` or `.mr_rwe__download` is not evidence by itself that a loader is absent**—Mid has both zero and still includes one. The stronger Supra evidence is the combined configured module table, zero download range, initialized namespace and lack of a demonstrated admission handler. A targeted exact-name check across all16 retained Supra5FFC segments finds no `__LoaderConnection`; that supporting byte search is not itself an absence proof.

Mid's loader is comparison evidence, not a portable extension or a way to enable a missing Supra service. No Mid code or settings were transplanted into Supra. Native service prefixes are bounded CPU fixtures, not external end-to-end loading demonstrations.

## Activation decision and remaining prerequisite

The demonstrated adapter still needs the [actual integration operations](HUD-DASHBOARD-CONTENTION-2026-12-04.md#actual-modifications-and-physical-activation-requirements): receiver-side code admission, owned-state initialization, upload/removal lifecycle access, the correct graphics task/context, and component withdrawal/unload. An ordinary HU QNX installation or access to a GPU IPC handle does not provide these operations. STOP restores display resources but does not undo the11 application-image changes or application-lifetime owner allocation.

No new Supra activation experiment is justified by the completed GCS/Mid comparison. The concrete evidence needed to resume is **a receiver-matched supported loader or extension contract/configuration**, identifying an instantiated Supra service, its permitted delivery interface, executable ABI, and graphics integration access. A generic INTEGRITY loading guide or a loader present only in another receiver build does not satisfy that prerequisite. A supported complete RAM-boot path could be an alternative only with target-specific evidence; none is demonstrated here.

The current evidence cannot establish the requested non-flashing physical activation. This is an unavailable integration prerequisite under the existing constraints, not universal mathematical impossibility and not a claim that flashing would automatically solve it. No vehicle procedure, debugger attachment, injection, startup change or deployment is authorized or prepared.

## Preservation and reproduction

The paired observation completes normally. HUD480×240 and cluster1280×480 baseline/final images are pixel-identical. All eight protected original images and isolated copies retain their pinned hashes. The native service fixture uses original bytes and never writes input files. No paired emulator remains running.

Tools and exact commands: [activation evidence README](../tools/v3_activation_20261204/README.md). Private root: `outputs/v3-nonflash-activation-2026-12-04/`. Key outputs: `paired-a/scene/namespace-snapshot.json`, `namespace-with-loader-server.json`, `services-final/report.json`, original static caller contexts and failed lookup controls. Original/native fixtures, read-only paired observations and physical claims remain separate.
