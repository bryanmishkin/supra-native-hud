# Supported RAM-loaded receiver application assessment

Follow-up: [initialized OS namespace and native Mid loader comparison](V3-NONFLASH-ACTIVATION-2026-12-04.md). A real Mid Dynamic Loader has zero `.loadertext` and `.mr_rwe__download`, so those two extents must not be treated as standalone absence evidence. Mid instead has a nonzero1.5MiB download range and an actual loader module/task. Supra's tested boot table and initialized namespace lack that corresponding module/service. GCSConnection is an existing local GPU service, not established application admission.

**No supported RAM application-loading route has been demonstrated on the retained Supra 008 receiver.** The newly investigated ELF reference writes crash-dump headers; it does not accept a program. Exact build metadata and a fresh initialized paired run both show zero loader/download section extents. The system name-lookup fallback is initialized, so this result is **not** explained as a missing name service. Its presence does not establish a loader server, external ingress or permission to execute a new application.

This is a bounded assessment of the concrete leads below. It does not establish that every private vendor interface is absent, nor that changing firmware would automatically solve graphics ownership. No new source-backed external loader candidate was identified for a program-upload experiment.

## What supported loading would require

INTEGRITY supports configurable dynamic loading as a platform feature; Green Hills describes selecting only required functionality through its integration utility. This is not evidence that Toyota's receiver includes or exposes it. [Green Hills platform description](https://www.ghs.com/news/20040731_INTEGRITY.html).

Candera's R-Car H3 example uses a particular INTEGRITY kernel, MULTI and `loadDynamicDownload` through `rtserv2`. That is a development-board workflow, not a documented Supra endpoint or drop-in receiver app. [Candera procedure](https://doc316en.candera.eu/books/target-setup-for-r-car-h3-with-integrity-os/page/running-the-player-demo-application-on-r-car-h3-integrity/revisions/1604).

A usable non-flashing route still needs these in the **existing receiver build**:

1. An instantiated loading service and externally reachable, permitted delivery contract.
2. Matching executable format, ABI, dependencies and application/resource configuration.
3. Permission and an existing interface to the HUD consumer/compositor. Loading an isolated process alone does not establish access to the current application's scene objects.
4. Demonstrated automatic factory priority, failure recovery and removal of experimental state.

The concrete missing evidence is matching receiver integration/SDK documentation or a stock example showing the loader service, delivery endpoint and graphics permissions. General INTEGRITY documentation does not supply it. No vehicle capture or receiver change is requested.

## Reused evidence — not rerun

| Existing lead | Established boundary |
| --- | --- |
| Boot loading/ELF timing text | Timing report at `0x4080bef0`, not an image-admission handler. |
| `loader_pages` at `0x408a71f8` | Named client sends opcode `0x82` plus a scalar/object token, with cleanup-loop callers and release fallback. Previous fixture modeled lookup/IPC; it did not establish a server. |
| Static boot-module walker | Fixed initializer table and startup caller; not runtime program delivery. |
| OS ResourceManager | Local object operations and default callback tested; no exposed executable loader. |
| HU package broker and DLT file plugin | HU process lifecycle and outbound export; no demonstrated receiver application loading. |
| Boot/service coverage | All 16 retained boot sections included; verified six-service registry and completed Track C identify no loader ingress. |

Sources: [previous loader assessment](HUD-VOLATILE-LOADER-CANDIDATE-2026-12-02.md), [native extension investigations](HUD-NONFLASH-EXTENSION-2026-12-02.md), [stock environment](HUD-STOCK-SERVICE-ENVIRONMENT-2026-12-02.md), [HU delivery](V3-HU-NAMED-DELIVERY-2026-12-02.md), [Track C closure](V3-TRACK-C-CLOSURE-2026-12-02.md). Numeric uploads, converter admission and factory selectors were not retested.

## New ELF-reference experiment

ELF identification bytes at `0x408dfac8` are referenced by ARM routine `0x40837378`. Its wrapper at `0x40836f94` calls it at `0x40837004`; another ARM caller enters the wrapper at `0x40837298`. The wrapper supplies `0x00280004`, encoding `ET_CORE=4` and `EM_ARM=40`.

The CPU experiment executes the original wrapper, header construction and native copy routine. Only three output callbacks and the endianness global are fixture boundaries. Both byte-order cases emit exactly 52 bytes: an ARM core-dump ELF header with entrypoint zero. All native writes stay within the fixture stack. No incoming executable is parsed, mapped or started.

The raw scan also finds spurious Thumb interpretations at `0x40836a76` and `0x40836fda` within the established ARM stream. These are explicitly discarded, not additional callers. Another ELF-ident reference exists in the retained SystemErrorHandler component; that second implementation was inspected but not separately executed.

Evidence: private `native-support.json`, reproduced by `tools/v3_ram_loader_20261203/audit_support.py`. This is CPU execution of a writer, not external application loading.

## New section metadata and initialized-state check

The linked section records in `5ffc-408da720.bin` describe:

| Section | Start | Size in bytes |
| --- | --- | ---: |
| `.text` | `0x40800000` | 894440 |
| `.loadertext` | `0x408da600` | 0 |
| `.download` | `0x4167a500` | 0 |
| `.mr_rwe__download` | `0x4167b000` | 0 |
| `.mr__core` | `0x4167b000` | 2097152 |

The parser follows and validates actual linked records. Zero extents weigh against treating these sections as an available dynamic loader, but do not alone exclude code elsewhere or a different configuration.

A fresh paired Supra 008 boot read the same records at the application's normal loop and confirmed all three zero extents. Other observations:

- Cached `loader_pages` handle at `0x410488f4` was zero: **not yet resolved**, not a failed lookup or server-absence result.
- Primary lookup context `0x41048a58` was zero; fallback `0x41048a54` held `0x52a03500`.
- Native helper `0x408aee08` uses that fallback before IPC through `0x408a87d0`. A primary zero therefore does not establish a failed connection.

Bounded caller inspection resolves clients for timing, Ethernet resources, GPU memory/registers, core output, configuration I/O and TCP/IP, besides `loader_pages`. Dynamic-name callers remain unresolved in the private context report; a generic resolver or client reference is not a registered loader server. No complete accounting of all kernel services or indirect callers is claimed.

The paired run used read-only debugger observation: a temporary hardware breakpoint, memory reads and detach. No injected native calls, register writes or memory writes occurred. Existing emulator kernel/hardware compatibility adaptations remain as in the established baseline; this is not bare physical hardware. No new component or permissive service was substituted.

## Cleanup and preservation

Both baseline/final STOP requests received `7102a102`. Final HUD 480×240 and cluster 1280×480 match their baselines with **zero changed pixels**. The runner reports no errors and exits normally. All eight protected original images and their isolated copies match pre-run SHA-256 values. Original firmware/profile bytes remain outside Git.

The vehicle was not connected or accessed. Installed V1/V2, their runtime sources and physical receiver state were not changed. No receiver program was uploaded, patched or flashed.

## Reproduction and retained evidence

From the workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/v3_ram_loader_20261203/audit_support.py --decoded outputs/hud-external-command-2026-11-30/decoded008 --output outputs/v3-ram-loader-2026-12-03/native-support.json
work/analysis-venv/bin/python work/supra-native-hud/tools/v3_ram_loader_20261203/verify_run.py --workspace . --experiment outputs/v3-ram-loader-2026-12-03/paired
```

The paired experiment uses the existing `stock-service-environment/prepare.py` and runner. Its frozen `source/read_service_state.py` is the new `observe_runtime.py`. To repeat, prepare a **new** experiment directory, copy that observer into its source directory, then run the prepared `source/run.py` with `--workspace` and `--experiment`, keeping the normal 80-second settling period. Never reuse a completed scene directory.

Private root: `outputs/v3-ram-loader-2026-12-03/`. It retains component hashes, raw/native caller evidence, section/output results, frozen observer/runner sources, boot logs, runtime reads, baseline/final screenshots and cleanup verification. The support verifier asserts exact OS and metadata hashes before execution.

## Decision

RAM loading remains an **unproved deployment prerequisite**, not an available V3 installation option. The ELF and section leads do not supply it; initialized name lookup is neither loader admission nor server-absence proof. Current evidence supports no external program-upload test, and no stock external full 408×132 Supra route has been demonstrated.

Resume this route with a specific service/provider registration, matching build configuration or documented receiver delivery contract. Existing emulator-only full-area rendering remains implementation evidence, not supported RAM deployment.
