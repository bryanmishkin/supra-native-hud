> Latest controlled result: [32 distinct full-area updates and exact cleanup now pass](HUD-DOUBLE-BUFFER-2026-12-02.md). The one-frame/timeout results below remain historical failures of their specific paths. A stock external binding is still unproved.

# TestBmp runtime updates and external delivery boundary — 2 December 2026

## What is proved

Twelve newly generated, numbered 408×132 frames render through the actual paired008 TestBmp scene when their pixels are injected at fresh native bitmap creation. Each complete 53,856-pixel crop matches its source exactly at framebuffer origin (36,54). The source frames were not stored in the emulator asset package. Both complete displays return pixel-exactly to baseline after STOP. Original emulator images and the isolated experiment images retain their expected hashes.

This is **controlled runtime-injection proof, not proof of an external stock-interface binding or a continuous deployable performance HUD**. The debugger supplies each frame before native image creation. The experiment switches through factory selector5d before returning to5c; intermediate factory artwork is present. It is not flicker-free streaming or a refresh-rate benchmark. RPM digits are synthetic fixture values, not live telemetry; the fixture tach is static.

## Actual external upload test

With TestBmp actively displaying custom A, the ordinary B00E resource API accepts four uploads to ID0x01000009, alternating B/A/B/A, with resource presence and refresh acknowledgments. Read-only observations of TestBmp's native bitmap confirm its pixels remain A after every upload. The screen also remains A. An A upload matching the already visible A is not an update success. This specifically establishes that upload and refresh alone do not bind that resource to TestBmp; it does not exclude every possible external binding operation.

The API's list profile advertises128×128 resources. These408×132 packets are emulator diagnostics only, consistent with previous accepted offline tests; they are not admitted car traffic.

## Redraw and lifetime findings

A separate exploratory run changes the existing TestBmp pixel buffer after native image creation. The displayed image remains A. Repeating selector5c also leaves it unchanged. Alternating5d→5c restores the package-backed A and ends the old bitmap object's lifetime. A subsequent identity guard detects this; that exploratory run is retained as failed, not a clean update proof. The final harness reacquires the new bitmap on every iteration and never intentionally writes through an old object's pointer.

The successful experiment observes the actual native return at Thumb0x2981ee, checks executing bytes against the exact008 image and checks the selected asset name. It acquires the returned bitmap descriptor, verifies408×132 dimensions, writes only its current pixel allocation, resumes native image creation/rendering, compares the screenshot, then restores the allocation while its descriptor identity still matches. All12 iterations pass. It removes breakpoints and restores any still-valid owned pixel mutation before final STOP.

This localizes two distinct requirements: a producer must supply pixels to the correct binding, and the scene must rebuild/invalidate its displayed image. A generic resource-upload acknowledgment establishes neither requirement for TestBmp.

## Reproduce and evidence

Source: `tools/emulator_picture_selection_008/testbmp-runtime/{run.py,probe.py,analyze.py}`. First prepare a fresh isolated asset copy with the earlier `testbmp-scene/prepare.py`, then:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-runtime/run.py --workspace . --experiment outputs/testbmp-runtime-new
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-runtime/analyze.py --experiment outputs/testbmp-runtime-new --original outputs/hud-full-emulator-008/supra-mid
```

Commands run from the parent workspace with its existing private dependencies. Successful evidence is `outputs/v3-testbmp-runtime-h-2026-12-02`: actual scene captures, all16 external resource transactions, diagnostic replies, current bitmap identity, generated sources, and `runtime-analysis.json`.

Earlier attempts remain separate: initial debugger pause timeouts/missed callbacks did not test updates; the short-settle run had factory-speed baseline drift and is not a clean cleanup pass; the first switch-away experiment failed its stale-descriptor guard. Long debugger attachment pauses interfered with the paired emulator; the final harness uses bounded short interruption handling. No failed attempt is counted as an interface rejection or a successful stream.

Installed V1, V2 runtime and physical receiver were not accessed or changed. There is still no admitted full-area V3 car test.

## External update control without a debugger

The separate unmodified-assets run `outputs/v3-external-updates-b-2026-12-02` submits40 alternating A/B source uploads, alternating owned IDs0x01000008/09, table-reference changes and refreshes while keeping the existing list consumer focused. All175 transactions are acknowledged and resource removal/absence checks succeed. Both displays clean up exactly and the original-image hashes are checked separately. However, the A/B control captures are identical. The explicit different-controls assertion fails: acknowledgments and40 self-consistent captures are **not** a live-update rendering pass. This closes a specific missing positive-control check rather than proving the requested external stream.

The follow-up additionally withdraws and reacquires focus for every frame. Its source is `external_updates.py` with `run_external.py`; `analyze_external.py` requires different A/B controls, matching repeats, clean display restoration and unchanged image hashes. Any result stays scoped to the existing list icon and cannot establish TestBmp binding or full-area delivery.

The follow-up `outputs/v3-external-updates-c-2026-12-02` passes12 externally driven A/B captures across118 transactions with focus withdrawal/reacquisition. All repeat captures match their respective controls, and A/B differ by20 pixels in the list icons. Both displays restore exactly and all eight original/input images retain their hashes. The12 captures span8.44 seconds of this deliberately paced test. This is a positive external delivery/rendering control in the small list consumer; focus cycling and popup output do not constitute the requested continuous full-area HUD.

## Combined external-to-TestBmp experiment with an explicit bridge

`outputs/v3-external-testbmp-bridge-2026-12-02` passes12 distinct externally supplied frames through the following chain:

1. Normal loopback B00E upload receives each newly generated408×132 image.
2. Normal list selection makes the receiver's native RLE decoder consume that upload.
3. A debugger observation at0x257eae reads the decoder's actual full-size pixel output and checks it against the transmitted source. The bridge takes its bytes from this native output, not from the expected source image.
4. **An emulator-only debugger pixel-copy/channel adapter supplies those decoded bytes to the freshly created TestBmp bitmap at0x2981ee. This step is injected and has no demonstrated stock external command.**
5. Native TestBmp image creation and the actual HUD renderer display the image. All53,856 pixels match the expected source for each of12 unique decoded frames.
6. The injected bitmap's original bytes are restored while its object identity still matches. Each case ends with STOP. Final resource withdrawal/removal and final STOP restore both complete displays exactly.

All eight pinned original/input firmware and asset images are hash-identical. This run uses the original asset package, without the earlier package substitutions. There is no physical receiver contact or modification. The debugger changes temporary pixel allocations, and the same native decoder/rendering functions continue to execute unchanged.

The critical qualification is that **this is a bridged dataflow proof, not the requested production external binding or continuous flicker-free HUD**. It interleaves list focus and TestBmp STOP and is deliberately paced for observation. Live telemetry, refresh-rate limits and a car installation path are not proved. The missing operation remains a deployable way to connect the externally supplied bitmap to TestBmp and invalidate/rebuild its displayed image without the debugger adapter and focus/STOP cycling. No such stock command is supplied by this experiment; no receiver firmware change or flashing is proposed.

Reproduction source: `run_bridge.py`, `bridge.py`, `analyze_bridge.py` in the same tool directory. Start from a fresh copy of the original `supra-mid` family, excluding generated `run/` and `out/` directories. The sender additionally requires the existing private full-image wire fixtures from `hud-table-selection-trace-2026-11-30`. Run from the workspace:

```sh
TESTBMP_SETTLE_SECONDS=95 work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-runtime/run_bridge.py --workspace . --experiment outputs/bridge-new
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-runtime/analyze_bridge.py --experiment outputs/bridge-new --original outputs/hud-full-emulator-008/supra-mid --manifest outputs/v3-testbmp-runtime-h-2026-12-02/asset-substitution.json
```

The analyzer checks native decoded bytes, each actual HUD crop,12 unique frames, both display baselines and unchanged image hashes. Its successful result deliberately retains `external_stock_binding_proven: false` and `continuous_flicker_free_stream_proven: false`.


## Held-focus refresh and concurrent TestBmp test

A concrete native refresh candidate was tested with no debugger or receiver runtime writes. In exact008 code, the focus callback at Thumb0x2b0bc4 dispatches the entertainment model through0x2b0ce8; this path resets the list cache through0x2b3960 before rebuilding its contents. Republishing the same active focus can therefore refresh resource data without first withdrawing focus. This is an external model publication, not an external invocation of the internal cache-reset address.

`outputs/v3-held-focus-refresh-2026-12-02` passes40 actual scene captures over20.35 seconds of deliberately paced updates. The two reused resource IDs each receive both A and B payloads, in A/B/B/A order, preventing a two-preloaded-images selection shortcut. All40 captures match their respective controls; A/B differ by20 pixels in the small list icons. The wire audit checks all280 stream requests as40 repetitions of upload, presence, table, two selection models, identical active-focus model and refresh. There is no focus withdrawal, selector switch or STOP during this stream. All292 transactions, including setup and cleanup, succeed. This is sampled held-focus update proof, **not proof that every intermediate display frame is flicker-free**, and not full-area delivery.

`outputs/v3-held-focus-testbmp-2026-12-02` then repeats that same external stream with factory TestBmp selector5c continuously active. All40 complete408×132 crops remain pixel-identical to the factory TestBmp control; **zero match the uploaded source pixels**. Thus the newly proved list refresh route does not replace the debugger bridge or refresh the TestBmp surface. This is a negative test of this specific route, not a claim that every possible interface has been exhausted.

Both runs restore both complete displays pixel-exactly after resource cleanup and final STOP. All eight pinned firmware/asset images in both original and isolated copies remain hash-identical. V1, V2 and the physical receiver were not accessed or changed. No car installation or full-area streaming test is admitted by these results.

Sources are `tools/emulator_picture_selection_008/testbmp-held-focus/{client.py,run.py,analyze.py}`. Use a fresh experiment directory containing an isolated `work/supra-mid` copy of the original family, excluding generated `run/` and `out/`. The runner consumes the existing private wire fixtures; it only connects to emulator loopback endpoints. From the parent workspace:

```sh
TESTBMP_SETTLE_SECONDS=95 work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-held-focus/run.py --workspace . --experiment outputs/held-focus-new
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-held-focus/analyze.py --experiment outputs/held-focus-new --original outputs/hud-full-emulator-008/supra-mid --manifest outputs/v3-testbmp-runtime-h-2026-12-02/asset-substitution.json
```

Set `TESTBMP_ACTIVE=1` for the concurrent factory TestBmp experiment. The analyzer explicitly reports `fullarea_external_binding_proven: false` and `continuous_flicker_free_proven: false` for both recorded runs. Its successful exit indicates internally consistent evidence and clean restoration, not achievement of the full-area goal. The first run's older `combined-report.json` contains a copied, stale scope sentence about modified NAND; the independent original/copy hash checks and `external-updates.json` provide the correct scope. The runner's scope text is corrected in the committed source. No NAND was modified in either run.

Private evidence archive: [v3-held-focus-evidence-2026-12-02.zip](https://drive.google.com/file/d/1sfUQbBCf6ikArZXMtZiJ-p69Bf6i_g3q/view). Readback verifies7,789,623 bytes and owner-only permission. Archive SHA256: `f7b0edbf4846d0e771d5e85a5585b6e6d07ad86c924776a3d24b1ef0b00803d4`. It contains the tests, reports, loopback wire evidence and scene captures, without firmware images.


## P0 bridge, lifetime and invalidation experiments

The bridge does not install a provider, resource subscription, pointer redirection or persistent external binding. It intercepts the named asset getter return at Thumb0x2981ee and copies decoded upload bytes into that returned bitmap's current pixel allocation. The existing native wrapper subsequently retains the bitmap at wrapper+0x24 and creates a GPU image at wrapper+0x20. The missing bridge operation is therefore pixel supply into the named-asset consumer before GPU creation, not merely selection of an already externally bound texture. Subsequent updates also require native GPU refresh or recreation.

`outputs/v3-persistent-binding-2026-12-02` isolates these responsibilities using original firmware/asset copies and explicit temporary debugger pixel/dirty-byte writes. It binds custom A once; all408×132 pixels render exactly. After idle, the same descriptor and allocation remain attached. Writing B into that allocation succeeds and is read back exactly, but the display remains pixel-identical to A. Setting widget+0x1d to1 invokes the ordinary native dirty path: Thumb0x297fe2 dispatches0x29803c, which performs named lookup and creates another image wrapper. The returned pixels equal the original factory asset, not A or B. Three more dirty cycles likewise load factory pixels, without focus changes, selector changes or intermediate STOP. Memory addresses are reused across destroyed/recreated allocations, so equal pointers alone are not lifetime proof.

This proves a persistent native binding exists while the scene stays active, but CPU pixel changes alone do not refresh its GPU image. The widget's dirty flag is a rebuilding mechanism, not an in-place upload mechanism. Both complete displays restore exactly after final STOP; all eight image hashes remain unchanged.

A separate candidate at ARM0x365d40 checks the attached bitmap and submits its pixels to the existing GPU image through0x115780. The controlled follow-up invokes this native function at the widget's normal tick boundary, while preserving/restoring register state. It is debugger-directed execution and must never be described as a stock external command. Its outcome is recorded separately below.


The GPU-upload-only trial (`v3-persistent-gpu-2026-12-02`) returns1 from all12 native calls while keeping the bitmap, allocation, wrapper and GPU handle unchanged. Nevertheless, all12 actual framebuffer crops stay A; the six nominal A matches do not count as successful changes. The follow-up (`v3-persistent-gpu-notify-2026-12-02`) also calls property vtable+0x64 (ARM0x33cb34) on each failed B frame, without changing the output. Further tracing shows this method prepares/caches property state through0x354068; calling it is **not evidence that the final render target was invalidated**. A third trial (`v3-persistent-gpu-cache-2026-12-02`) releases/recreates only the GPU resource through0x365ce0/0x365bd0, preserving the attached bitmap and wrapper, and likewise leaves the output A. The GPU handle's numeric value is reused; this does not imply the GPU resource lifetime continued.

All three trials have pixel-exact cleanup and unchanged image hashes. ARM0x136260 confirms the upload routine reads bitmap+0x14 directly, ruling out a different converted-source pointer in that getter. A fourth candidate combines0x365d40 with native Thumb0x19fcfc, called by the widget's normal dirty path before image rebuilding. That function reaches0x19d26c/0x19d20c and sets a matching render-entry flag. This separates final target invalidation from image recreation; its result is recorded below.


The render-invalidation trial (`v3-persistent-redraw-2026-12-02`) produces one exact A→B change across408×132 while the original bitmap, wrapper, GPU handle and scene stay bound. There is no intermediate selector change, focus change or STOP. The second native upload call then fails to return within five seconds. The cleanup STOP is acknowledged, but the saved HUD differs from baseline by9,174 pixels; the cluster matches baseline. The emulator process exits and all eight on-disk images remain unchanged. **This trial fails continuous updates and display cleanup.** Its single changed frame is evidence for the invalidation candidate, not a deployable stream. A follow-up coordinates both native calls within one widget tick and uses a20-second return timeout with stopped-register diagnostics.


The coordinated retry (`v3-persistent-coordinated-2026-12-02`) repeats the exact full-area A→B change with one persistent binding, then times out on the next upload after20 seconds. Its stopped PC is0x4080cb58, outside the receiver application image. This register snapshot alone cannot distinguish scheduler context, a blocked graphics operation, an emulator issue or an unsafe injected-call context. It must not be described as a demonstrated firmware limitation or GPU-fence diagnosis. STOP acknowledges, but the final HUD capture again differs by9,174 pixels; cluster cleanup is exact. The emulator exits. All original and isolated image hashes remain unchanged. This trial is failed overall despite the real first changed frame.

### Priority disposition

| Priority | Investigation | Evidence / remaining work |
|---|---|---|
| P0 | Exact bridge operation | Identified: supply native-decoded pixels to a named bitmap before initial GPU image creation; no lasting external-resource association is installed. |
| P0 | Persistent bitmap binding | Demonstrated while the scene stays active; the successful A→B update retains bitmap, allocation, wrapper and GPU handle. |
| P0 | In-place updates | CPU writes verified. Upload plus render invalidation changes the full408×132 scene once in two runs. Repeated operation and cleanup fail; no continuous-stream claim. |
| P1 | Native invalidation | Widget dirty reloads factory assets. Separate render-entry invalidation enables the first actual change without scene reconstruction; repeated scheduling remains unresolved. |
| P1 | Double buffering | Not yet demonstrated. Next controlled candidate is updating an inactive GPU resource and swapping only after completion, with explicit ownership and lifetime checks. |
| P1 | Factory arbitration | Not tested for this new runtime path. Successful V2 handoff evidence does not transfer to TestBmp. |
| P2 | Permanent implementation | Undetermined. No stock external binding has been found; these injected calls establish neither a deployable runtime extension nor a need to modify firmware. V1/V2 and receiver firmware stay unchanged. |

Sources: `tools/emulator_picture_selection_008/testbmp-persistent/`. `run.py` tests pixel mutation and native dirty reload; `run_gpu.py` tests upload plus property-state preparation; `run_cache.py` tests GPU-resource recreation; `run_redraw.py` tests separate upload/render invalidation; `run_coordinated.py` keeps both native calls in one tick. Each uses fresh original emulator copies and the existing private workspace dependencies, with `TESTBMP_SETTLE_SECONDS=95`, `--workspace .`, and `--experiment outputs/<fresh-directory>`. Run `analyze.py` with the experiment, original family and prior pinned asset manifest arguments as in the held-focus experiment. Analyzers intentionally fail the two timeout/unclean runs. A matching frame count alone is insufficient: actual distinct images and cleanup are separately reported. All experiments are offline only, and none is an admitted car test.

Private six-run evidence: [v3-persistent-binding-evidence-2026-12-02.zip](https://drive.google.com/file/d/10fHOS4jCO3dFLPa3tj9kIYCAmPuVMEBf/view),5,366,359 bytes; SHA256 `40d6b029da9ffb8127f9f44505ab985f3648abf17116e4b273030df42fe3aa12`. Contains successes and failed/unclean runs, scene captures, reports and research sources; no firmware images.
