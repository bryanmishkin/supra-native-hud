# Native rotary shift-RPM control — 7 December 2026

The owner selected the working Media/Radio entry and approved replacing the
increase/decrease buttons with a native rotary control. The vehicle, installed
repaired V2.1, receiver firmware and separate V4 work are unchanged.

The owner's subsequently supplied research commit
`b5b123499a74c7b0b41d1387ec00c6678509303b` has been incorporated by fast-forward
without changing the selected Media placement. Its [placement evidence and
generator](../tools/menu_placement/README.md) establish a separate My Vehicle
entry in the native emulator. A new offline descriptor combines that placement
with this slider and preserves the complete action/model/state tree. That
combined descriptor is prepared only, not executed in this turn. The nested
factory Displays/HUD parent and physical-car placement remain separate questions.

## Interaction and implementation

Open **Performance HUD → Shift light RPM**, press to edit, then turn the
controller. Each turn sets and atomically saves the RPM. Press finishes editing;
Back returns while keeping the last successfully saved value. There is no
preview/cancel contract. Range remains1,000–7,000 RPM in100-RPM steps, default6,500.
The existing dashboard enable, shift-light enable and flash controls remain.

The actual native XML parser selects `CAbstractSliderImpl` for the default
`raGaugeModel`. An initial native probe with min1000/max7000/increment100 still
produced unit-sized changes. The model therefore uses positions0–60, mapped to
1000+100×position. The native model reports61 positions (`NumberOfSteps=61`),
including both endpoints. Change action30 saves; confirm action31 accepts the
same value without rewriting it, or retries a failed save. Bounds, focus and
current-application ownership are checked. A failed save preserves the prior
accepted preference and reports that value explicitly. The worker and preference
format are unchanged. The native slider owns its edit position; the plugin seeds
it at initialization/page entry and updates the RPM text on each successful turn.

The public [RHMI resource reference](https://bimmergestalt.github.io/BMWConnectedAnalysis/rhmi-resources/)
documents gauge/changeAction as a starting point. Actual retained parser,
model-binding instructions and native callback execution establish this specific
contract. No factory predicate, widget implementation or application callback is
patched to manufacture acceptance.

## Captured failures and interaction decision

Probe A established native callbacks but used an older shader map; its blank
screenshots are not a visual pass. B rendered6500→6600→6700 and saved6700. Its Back
test exposed a mismatch: the label reopened at6700 while the slider retained56
(6600). The file still contained6700. C withheld model publication on focus loss;
that did not fix the mismatch. E tried a100ms native-queue refresh on re-entry;
that also did not fix it. Neither is relabeled a successful cancellation test.
The initial D build had an unresolved Runnable D2 destructor import, failed its
static audit and was stopped. The E build fixed that import, not the Back issue.

Those unsuccessful preview/cancel sources, verifier and artifacts are retained
privately. Final implementation F removes that interaction entirely: rotation
saves immediately, matching the existing native edit lifecycle. Native edit
teardown can issue confirm after page focus is lost; the existing focus guard
rejects that late callback. No delayed refresh/Runnable remains in the final
production plugin. This is a deliberate interaction change, not proof that the
failed cancel behavior was repaired.

The B restart test announced the emulated display too late and its Menu input
left the settings page. Later runs announce at each controller initialization
before the existing one-time page request. This is an emulator initialization
requirement, separate from physical controller behavior.

## Validation

**F passed in the native head-unit emulator.** [Sanitized verification](evidence/v22-native-rpm-slider-20261207.json) records the frozen log and ten screenshot identities. The run used controller input through the existing native event bridge; no host-side setting callback or preference seeding supplied a result.

| Check | Observed result |
| --- | --- |
| Initial page | 6500 RPM, position55; preference absent/default |
| Two clockwise turns | 6600/56 then6700/57, each saved before confirmation |
| Press to finish | Remained6700/57 |
| Decrease, Back, reopen | File, text and position all6600/56 |
| Restore6700 and restart application | New native PID577576 replaced577575; all four preferences reloaded |
| Reopened after restart | 6700 RPM and position57; complete PNG identical to pre-restart6700 capture |
| Five quick clockwise inputs from6700 | Clamped at7000/60; no out-of-range setting |
| Three quick counterclockwise inputs | Returned to6700/57, saved, then Back returned to main |
| Cleanup | Only this emulator stopped through its own QMP socket; launcher exited0 |

Quick inputs were spaced250ms apart at the host bridge. This establishes the bounded sequence, not physical-controller latency or a throughput benchmark. The final main page was also captured. Numeric text and native controls were visually reviewed; background/track rendering limitations remain below.

Production binary SHA-256: `f3bc8195f1c62855fcb3608be58975d8639e4bf69b612fd89ab5896bbfce2512`.
Instrumented native-test binary: `e217041cebbf434e935174b3a46236b2ff4237084783b4320ec871aa677ac6e6`.

Recheck frozen private evidence with:

```sh
python3 tools/v22_native_hmi/verify_slider_evidence.py /private/slider-native-f --output /private/new-verification.json
```


Host action tests pass all61 persisted positions, invalid bounds, duplicate
confirmation without a rewrite, failed atomic save preserving the accepted
value, retry, focus-loss rejection and reload. The non-V2.2 settings regression
also passes. Separate production and instrumented QNX6.5 ARMv7 builds pass the
43-word vtable/import audit against retained target libraries, with zero
unresolved strong symbols. Both are ARM ELF32 EABI5 shared objects; compilation
is not target execution.

Private evidence is under `outputs/v22-native-slider-20261207`: original failed
probes, native disassembly, sources, target artifacts, build logs, hashes, launch
manifests, ordered controller input, serial output, read-only native scene data
and unaltered1440×540 QMP framebuffer screenshots. The existing platform graphics
and controller accommodations are disclosed in the earlier native-menu report.
No host-drawn menu, direct action call or preference seeding supplies acceptance.

## Remaining deployment qualification

Instrumented native application behavior, uninstrumented package build and
physical installation remain separate claims. Physical knob behavior, current
target plugin/storage compatibility and whole-head-unit reboot persistence have
not been tested. Some emulator background/slider-track rendering remains
incomplete; readable numeric labels and controller behavior are separate from
visual fidelity of those factory graphics. This remains a review package with no
installation script or authorization to change the car.
