# Autonomous native evidence contract

`analyze.py` reads saved actual scene captures and native-component telemetry. It does not control the emulator. Run with `--manifest manifest.json --output analysis.json`. Exit2 means one or more acceptance categories remain incomplete; consult category results rather than treating missing instrumentation as a rendering failure.

Manifest paths are relative to the manifest directory. Required structure:

- `frames`: list of `{frame, monotonic, hud, expected}`. `hud` points to the full480×240 actual scene capture; `expected` is an independently generated408×132 source image. Increasing frame IDs and times are required. ROI is fixed at36,54–444,186.
- `requirements`: optional `{exact_unique_frames:32, duration_seconds:60, native_completed_hz:1, memory_warmup_seconds:5,max_live_gpu_images:3}` defaults. Higher target cadence should be explicit.
- `telemetry`: JSONL path. Read-only QMP snapshots of native component state are acceptable; no guest writes/calls after boot. A running sample has `{event:"sample", phase:"running", monotonic, completed_frame, allocations, frees, owned_bytes, live_gpu_images, private_owners}`. A `stopped` event supplies final balanced allocation/free counters and zero private ownership.
- `cleanup`: `{hud:{before,after},cluster:{before,after}}` full scene PNG paths.
- `scenarios`: list of `{name,kind,required_events,comparisons}`. Kind is `factory-coexistence` or `failure-recovery`. Comparisons contain `{label,actual,expected}` complete scene paths. Required events must appear in order in telemetry records with matching `scenario` names.
- `original_files`: list of `{path,sha256}` describing untouched input images. Retain modified-image hashes and patch/build manifest separately.
- `execution`: `{debugger_attached:false,host_runtime_memory_writes:0,host_directed_native_calls:0,native_loop_in_guest:true,physical_vehicle_contact:false,launch_record:"launch.json"}`. Launch JSON records actual `argv` and environment used. This is runner provenance, not a mathematical proof that an unknown process could never attach.
- `errors`: unexpected experiment errors, empty on acceptance.

Sampled screenshots establish only their captured frames. Native completed counters measure component completion cadence, not optical refresh. Memory acceptance covers only the component's own allocations/references, not the entire guest heap. Count native GPU allocations/deletions correctly; reused handles do not prove resource reuse. At least three post-warmup samples must have stable owned bytes and at most the configured live GPU image limit (default three: original plus two work buffers). Final component allocations/frees must balance, with no private owners remaining. Factory-owned baseline resources are excluded from private accounting.

Factory comparisons need a real control capture of the same factory condition without the component plus recovery output afterward. A static-background match alone is not warning arbitration. Failure scenarios should include producer stall/disconnect, rejected/truncated frame, controlled allocation failure and repeated stop/restart where implemented. One accepted case per category does not mean all factory/fault cases are exhausted.

Modified-emulator success is not proof of a stock external binding or a car-ready install. Missing telemetry must remain unknown; never synthesize counters merely to satisfy this schema.

## Whole HMI heap samples

`heap_stats.py` supplies `heap_stats(reader)` and `segments(reader)`, where `reader(virtual_address,size)` reads only an immutable captured memory buffer. `snapshot_reader(bytes,virtual_base)` adapts a contiguous QMP physical-memory dump. The008 guest virtual-to-physical bias used in prior captures is0x197f0000; verify it in the current boot before relying on it.

The allocator-global structure begins at0x11527ec. Read that header and the segment descriptors before choosing capture ranges. The retained normal boot has one8,242,720-byte segment beginning at0x11529e0, so VA0x1000000..0x2000000 covers its metadata and chunks. Do not assume later boots cannot allocate additional segments. The walker checks bounds/cycles and rereads control fields; retry inconsistent live snapshots without treating them as leaks. A QMP dump without pausing CPUs is not guaranteed atomic.

`verify_heap_stats.py` compares the host walk against the unchanged native diagnostic0x193550 on retained RAM; only its logging sink is intercepted. The retained native/host results agree on managed8,242,720 and in-use5,487,944 bytes. The metric includes the HMI heap, not device/GPU pools or every guest allocator. The native runtime's C allocator is a separate implementation, so component allocations should use the known HMI allocator where consistent with the established ABI, or account separately.

For sustained tests retain periodic footprint, maximum-footprint, in-use, free and chunk-count samples with frame sequence/time. Compare like-for-like steady phases and the final baseline after cleanup. A high-water footprint need not shrink after freeing objects; in-use and chunk counts are the useful leak indicators. Native-component private allocation/GPU counters remain necessary for the other ownership domains.

## Native-client adapter and heap accounting

`analyze_run.py SCENE --output REPORT` reads the actual native-client manifest,
launch receipt, QMP log, all `native-*-hud.png` captures, native state samples and
heap samples. It checks every saved custom-scene capture, including captures the
client omitted from its exact-only frame list. Native phase is retained with any
mismatch; reaching the configured frame limit does not hide later factory-grid
captures. Repeated exact frames are counted separately from distinct frames.

The recorded QMP observation allowlist is capabilities, query-status, exact
`info registers`, and a single bounded `pmemsave ADDRESS LENGTH ABSOLUTE_PATH`.
It does not allow pause, write or call commands. This establishes what the
recorded runner did, not what an unrecorded process could have done.

Heap samples report numerical stability and rendering-qualified stability
separately: idle flat heap usage is not proof of memory stability while rendering.
The default post-warmup in-use-byte range tolerance is zero. Exact final baseline
comparison includes in-use bytes, used chunk count, managed bytes and footprint.
Allocator footprint retention and native asset retention remain explicitly
reported even when component-owned objects are fully released. A warmed control
must be recorded separately; it does not erase the cold-run delta.

`analyze_heap_retention.py BEFORE AFTER --output REPORT` enumerates newly occupied
or differently sized allocations from validated HMI snapshots. Same-address,
same-size reuse cannot be distinguished, and allocation identity is not object
lifetime proof. Verify retained asset pointer chains before assigning ownership.
