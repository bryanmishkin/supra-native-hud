# Initialized 008 package lifecycle experiments

The paired emulator executes native package registration/removal and notifications with its real TLS and graphics runtime. A uniquely named custom image renders pixel-exactly across 408×132 after one research-only binding. Eight subsequent package replacements leave that retained image on its first pixels. Both displays return exactly to their baseline after cleanup. This establishes a specific lower-level notification result, not impossibility of stock refresh or external delivery.

V1/V2, the physical receiver and original firmware images remain unchanged. Package memory injection and directed calls are research instruments, not a deployment interface.

## Evidence and corrections

Private experiments are under `outputs/v3-initialized-named-runtime*-2026-12-02`:

| Run | Observation | Interpretation |
| --- | --- | --- |
| A | Minimal package rejected under actual manager flags `0x1202` | Fixture lacked numeric-format metadata; not a receiver limitation |
| B | Corrected `float` metadata permits registration; CPU bitmap assertion fails | GPU upload may release CPU pixels; that assertion was wrong |
| C | Eight replacements, but initial custom image not retained | Not admissible as an automatic-refresh negative |
| D | Exact selected factory name overlaid eight times; factory grid remains | Existing first-registered package wins duplicate-name lookup |
| E | Correct unique custom first frame and retained wrapper; all eight screenshots retain variant A | Lower-level package notifications alone do not reload this retained GPU image |
| F | Forced blocking application initialization from widget tick waits inside OS | Scheduling failure; not evidence that stock application reload cannot work |
| G | Main-loop scheduling returns, eight native lookups match replacements, but initial custom frame absent | Scheduling repaired; not admissible as a refresh test |
| H | Proven widget-tick initial binding, then main-loop application requests; eight native lookups match replacements while retained pixels remain A | Specific retained-image reload limitation reproduced with correct initial rendering and scheduling |
| Startup A | Twenty repeated stops at the same instruction | Observer failed to step over breakpoint; no twenty-call claim |
| Startup B | Explicit step-over records distinct actual startup and recurring UI-loop calls | Real caller/TLS scheduling evidence |

E's matches are `[true,false,true,false,true,false,true,false]` because the expected frames alternate A/B while every rendered frame stays A. These are not four successful refreshes. E restores package count from three to two and clears both HUD and cluster pixel-exactly.

C and D additionally perform 24 external numeric bitmap replacements each after debugger detachment. In D, all 24 uploads are accepted; all 20 captures with TestBmp active retain the factory image. These uploads exercise the established list-image service, not named package admission. Final HUD and cluster both match baseline exactly.

## Native context and lifecycle

The live package manager at `0xd12a80` validates with flags `0x1202`; its real owner is supplied, not bypassed. Package metadata includes the supported `float` representation. Registration `0x2e5bf8` and removal `0x2e5c88` execute their real notification `0x2eb3f4`, resource-map changes and global shared-resource assignment `0x127508`. `0x127508` is a shared-reference setter through `0x1143d8`; it is not itself an observer broadcast. No notification/GPU/TLS stubs are used in these paired runs.

Selection is identified at `0x2981ee` only after verifying the selected bitmap dimensions are 408×132. Its factory name is `Imports#hud#hud_TestBmp#0x5c_m15_grid_and_circles`. D uses that exact name. E uses a unique name and one directed typed load, queue dispatch, shared-image assignment and property preparation. Subsequent updates do not explicitly reload, assign or invalidate the image, and do not cycle focus or STOP.

Calls run with actual GHS TLS `r4=0xb928000`. The harness saves/restores the full register packet and CPSR. A zero CPU bitmap field after upload is not interpreted as missing graphics context; rendered pixel equality is the authority.

The higher-level `0x195ab2` interface is an application initialization state machine. Actual startup observation shows `(1,0)` requests from the registration wrappers, `(0,1)` from the startup planner, and repeated `(0,0)` progression from main UI-loop call site `0x19c588`. Blocking progression inside the TestBmp widget callback is not equivalent to that scheduling.

## External admission boundary

The exact generated converter `0x3fdc66` was executed for every one of its 244 distinct advertised inputs. None maps to internal asset-list events `0x12a..0x12d`. This excludes that converter as the direct publisher mapping only. It does not exclude other services, indirect/computed writers or runtime loading mechanisms.

Internal memory/path/stream registration is established, but no externally admitted writer of those named package sources has been demonstrated. Accepting numeric image uploads does not establish named-composite admission or consumer attachment.

## Reproduction

From the private workspace root, prepare an isolated copy (refuses an existing destination):

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/named-runtime/prepare.py --workspace . --experiment outputs/new-named-runtime
NAMED_RUNTIME_SAME_NAME=0 NAMED_RUNTIME_SKIP_EXTERNAL=1 work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/named-runtime/run.py --workspace . --experiment outputs/new-named-runtime
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/named-runtime/analyze.py outputs/new-named-runtime
```

The runner uses only local emulator endpoints and original copied images. `NAMED_RUNTIME_BOOT_OBSERVER=1` observes startup without injected native calls. Each experiment preserves its source snapshot, report and failed runs privately. No car execution kit is qualified by these experiments.

## Corrected main-loop test H

H establishes the initial visible custom frame at the proven widget callback. Subsequent package replacements and `(1,0)` initialization requests run at `0x19c588`, immediately before the factory loop's regular `(0,0)` advance. The application loop executes normally between frames; no forced blocking initialization is used. All eight direct native package lookups return the exact current replacement pixels. All eight display captures retain variant A, and the shared image wrapper remains the same. Both displays clear pixel-exactly and package count returns to two.

This separates three observations: the package registry supplies changed pixels, the live application scheduler can advance without the F deadlock, and this retained bitmap still does not automatically reload. It does not prove a named composite with different dependency metadata behaves the same way. Nor does it establish that an external client can create the package or issue the internal requests.

To reproduce H, use the preparation command above and add `NAMED_RUNTIME_APP_NOTIFY=nonblocking NAMED_RUNTIME_SCHEDULE=0x19c588` to the runner environment. Frame zero is bound at the widget callback; only later initialization requests use the main loop.

The remaining deployment boundary is concrete: an admitted named-package/content writer plus a consumer reload/rebind operation. Existing V1/V2 numeric bitmap delivery continues to work but does not provide that demonstrated named-resource connection. Full-area external continuous refresh and automatic factory-priority acceptance remain unqualified for a car test.

## Native update contract correction

Disassembly of `0x127508 → 0x1143d8` shows shared-reference replacement and reference counting, not an observer broadcast. It must not be cited as proof that image observers were notified. The package update path also reaches kind-specific cache processing `0x2ec4f4` through native sites `0x314fc8` and `0x314ffc`; the bitmap-kind branch dispatches through the provider's bitmap-cache interface. The initialized tests execute original code, but no unobserved image callback is assumed from these routine names.

Positive control I explicitly creates a pending reload after every replacement. The queue remains nonempty and grows across active samples while pixels stay A. Both displays clear exactly afterward, but the older run did not verify final queue ownership, so its aggregate native-cleanup flag is superseded by `null` in the assessment. This is not complete resource-cleanup proof. Later controls add explicit final queue comparison.

Positive control J adds explicit native queue dispatch after each requeue. All eight package lookups match their replacements and the pending queue returns to its original empty state. The retained image still stays A. Both displays clear exactly. Therefore a missing queue tick explains I's backlog, but not J's unchanged rendered image. These controls do not establish sustained performance or whole-heap leak freedom.

## Reproduced native receiver restriction: active image binding

Run K adds read-only hardware observations at native binder entry `0x365b48` and its conditional return `0x365b5c` during queue dispatch. Initial binding has wrapper `+0x20 == 0`; the conditional return is not taken (CPSR Z=1). Each of seven subsequent replacements reaches that same binder with a nonzero graphics resource at `+0x20`. All seven take the conditional return with `r0=0` (CPSR Z=0), before replacing bitmap fields. The snapshots, registers and exact source disassembly agree.

This is a specific, reproducible stock-code limitation: **the native named-image reload helper cannot replace the bitmap of this actively GPU-bound wrapper in place.** It is not a missing TLS or graphics initialization error, nor merely an unprocessed package. K's eight lookups resolve the replacement pixels, explicit native queue dispatch returns the queue to empty, and seven live bind attempts are observed and rejected. No guard is patched or bypassed. Both displays clear exactly; package count and pending queue restore. Whole-system memory stability was not measured by this test.

The existing successful double-buffer architecture remains relevant because it prepares an inactive resource before switching the consumer. A non-flashing implementation still needs externally admitted named-package content plus an operation that replaces/rebinds the consumer or performs the inactive-resource lifecycle. Neither numeric upload acceptance nor package registration alone supplies those operations. This result does not rule out dependency-bearing composite packages, other consumer types, or a legitimate runtime extension; no exhaustive impossibility claim is made.

Reproduce K with `NAMED_RUNTIME_REQUEUE=1 NAMED_RUNTIME_DISPATCH=1 NAMED_RUNTIME_TRACE_BIND=1 NAMED_RUNTIME_SCHEDULE=0x19c588`, alongside the unique-name and skip-external flags above. It is a directed internal positive control, explicitly not the intended deployment architecture.

## Verified backups

Source/evidence documentation commit: `f6416a9` on `v2-ux`, pushed to GitHub. Private initialized-runtime archive: [Supra-V3-Initialized-Lifecycle-2026-12-02.tar.zst](https://drive.google.com/file/d/1LSMjahT9vgPb4S7TZ_TPzmXDtGsKgGzY/view?usp=drivesdk).

- Size: 362,580 bytes; Drive size and MD5 readback match local bytes.
- SHA-256: `f6e8dff4f69802effc581e8d105538dfce592ff2715952e8563249b7e876b045`.
- All 1,208 archive file hashes verified against its inventory, including failed runs and source snapshots.
- All eight original image hashes rechecked unchanged. Original firmware images, emulator working copies and private SDK material are excluded from Git and this follow-up archive; earlier archives retain their referenced evidence.
