# Dashboard withdrawal under contention and exact warning return

Saved: [verified GitHub and private Drive recovery](HUD-DASHBOARD-CONTENTION-BACKUP-2026-12-04.md).

The two requested defects are corrected in the modified-emulator adapter. Removal remains pending when its lock attempt fails; STOP cannot complete while the encoded buffer or graphics ownership remains. Deterministic ARM interleavings reproduce both bugs in the previous component and pass against the revised component. A separate normally running paired emulator confirms rendering, factory handoff and complete-display cleanup with the revised build.

The first dashboard returned after the captured refuel warning is now correlated to **upload generation 50, request sequence 51, resource 0x01000008, dashboard frame 19**. It replaces pre-warning generation 26/frame 0. All 408×132 returned pixels match that original B00E upload. Generation 50 was also the last input observed while the warning was active. These are simulated performance values, not vehicle readings.

The car, original inputs, installed V1/V2, existing V2 release kit and separate V4 work were not changed. This remains an explicitly modified receiver application in disposable emulator copies.

## Corrected synchronization and lifecycle

`component.c` now publishes successful removal requests through an atomic two-ID pending mask, independently of the mailbox lock. The receiver still performs its original resource removal first. The adapter restricts its source to the actual constructor-bound List owner, parent `+0xcf078`, with vtable `0x61a32c` and IDs 8/9. Another owner cannot publish these pending removals.

The next successful lock owner atomically exchanges and applies pending removals. A new bit published after the exchange remains pending. A fresh upload drains older removal requests **before** publishing its new generation, so an old removal cannot subsequently erase reused-ID content. Removing the other ID does not withdraw the current image. Native callbacks also drain removals when TestBmp is unselected.

STOP sets a persistent pending-cleanup flag and phase 4 before attempting release. It retains the requested final phase separately. Native callbacks keep retrying even after the original STOP has hidden the widget. Uploads which acquire the lock during pending cleanup do not publish new adapter content. The existing native upload result is preserved; the adapter counts that blocked publication separately.

Cleanup completion is published only while holding the lock, after encoded storage has been zeroed/freed and component-owned graphics references, GPU holds and byte accounting reach zero. A failed lock attempt cannot increment the completion count or reset the pending state. The control wrapper calls the original control handler before inspecting the resulting selection, so a queued input can survive a new START while STOP can clean it even before GPU initialization. Existing quarantined GPU-release retries remain separate from mailbox contention.

Completion is an event for the withdrawn generation. A later explicit upload may allocate a fresh queued input while the display is unselected; that does not retroactively change the completed STOP. Progress requires the lock to be released and normal callbacks to continue. This is not a guarantee of cleanup if a lock holder never returns.

The fixed-size TestBmp extension remains 204 bytes; its former unused divider/limit fields now report pending cleanup and target phase. The native owner tail is 156 bytes, including pending removal/cleanup fields and first-warning-return telemetry. The relocated native owner allocation is 1,694,788 bytes total. The source no longer treats a functionally unused GPU-owner count as proof that mailbox cleanup finished.

## Exact offline interleavings

`verify_contention.py` executes the compiled ARM adapter, the original RIC resource handling and original TestBmp control/selection instructions. It explicitly models graphics/decoder/OS allocation boundaries and writes the fixture lock to schedule the interleavings. It does **not** claim paired-display or physical concurrency proof. Native rendering is separately verified in the paired run below.

The previous component SHA256 `1ea86cb74b0a4c258361cfbe5a418e8fddbc79a794875e68e0b521a25606717a` reproduces both regressions:

- Removal issued while locked remains unapplied after unlocking and the next tick.
- STOP reaches phase 0 and increases its completion count while still owning the encoded buffer.

The revised component passes:

| Scheduled case | Verified result |
|---|---|
| Hold lock → remove → tick → unlock → tick | Removal stays pending, then invalidates the source and hides both custom nodes. |
| Reuse removed ID | New pixels render under the same resource ID. |
| Pending old removal → unlock → fresh upload before next tick | Old removal drains first; the fresh generation remains valid and renders. |
| Hold lock → STOP → repeated ticks | Phase4 and pending flags remain set; encoded pointer stays owned; completion count does not advance. |
| Unlock → upload while cleanup remains pending | New publication is counted as blocked; it cannot revive the old session. |
| Next normal tick after unlock | Encoded buffer frees once, ownership reaches zero and pending cleanup completes. |
| Restart after completion | Fresh input and the reused ID render again. |
| Remove neighboring ID while locked | The current other-ID image remains valid. |
| Both IDs removed while locked, followed by STOP | Both removal bits and cleanup remain pending, then drain completely. |
| STOP after upload but before display start | Queued encoded storage is released despite having no initialized GPU owners. |
| Removal while unselected | Normal callbacks still apply the pending removal. |

The final fixture checks four encoded allocations/frees, no duplicate frees, zero encoded pointer, zero private/GPU ownership and zero pending flags. Reports preserve each interleaving's native state. Earlier test iterations and the original-bug control remain alongside the release fixture.

## Paired emulator and warning-frame correspondence

Private evidence: `outputs/v3-dashboard-contention-2026-12-04/`, build B and serial paired `run-a`. The paired run uses no forced lock, debugger, host-written receiver memory or host-invoked callback. Its actual callbacks consume external B00E uploads normally.

The run accepts 53 uploads, displays 30 generations, matches all 24 distinct initial images, and produces 161 exact full-crop matching captures. During the warning, latest-frame replacement intentionally collapses intermediate inputs. All 30 temporary decoded bitmaps release, both alternate resources release, the one encoded buffer frees, and native cleanup/pending fields reach zero. Both complete displays return exactly to baseline. Original factory pixels and property binding are independently checked. HMI in-use bytes are equal at started/after-stream snapshots; these remain sampled HMI observations, not total-system endurance proof.

Warning proof is stronger than merely observing a nonzero frame count after recovery:

1. The adapter records the first generation assigned after the native warning gate clears, and the previously displayed generation. This happens in the ordinary native render callback.
2. The sender logs the original B00E request/reply, resource ID, upload ordinal and pixel hash for every accepted upload. No rejected or busy upload disturbs the one-to-one generation mapping in this run.
3. Upon observing the first native return, the sender stops further publication. The observer verifies that generation 50 remains both the current source and displayed generation while the delayed native PNG is collected. Any racing later upload causes an assertion, not a substituted generation.
4. Independent analysis reads the saved native mailbox/state bytes, decodes request 51 directly, and compares the entire 408×132 actual display crop to it. It also verifies that the returned pixels differ from pre-warning frame 0 and that the PNG export is newer than the last warning-active observation.

| Evidence | Result |
|---|---|
| Previous display |Generation 26, frame 0 |
| Last source observed during warning |Generation 50 |
| First native property replacement after warning |Generation 50, frame 19 |
| External request |B00E method 3, sequence 51, ID 0x01000008 |
| Returned full-crop RGB SHA256 |`a01c6884f935f8c480214085ef40884d6eca2ce575febaadfc81d0cb19b36c50` |
| Actual native screenshot |`run-a/scene/warning-return-03-hud.png` |

Across 101 warning-active observations both custom nodes stay hidden and the native displayed-frame count stays 26, while accepted input advances 26→50. All 97 stable warning screenshots match the complete established factory HUD/cluster control. The independent peripheral-stream audit verifies the single pinned refuel stimulus and unchanged other traffic. This still covers **that captured warning only**, not every alert or physical timing. Native memory reads and PNG exports are not atomic; generation stability and actual export times are part of the acceptance conditions.

## Actual modifications and physical activation requirements

The revised component is 6,166 bytes, SHA256 `93c1c548ed88972ad874f2c454588e2f2ab9a01d02ad3764ae533deeb41a0743`. The private build manifest pins the original exact 008 input, source/compiler command and all 11 application-image change regions. The experiment still changes the TestBmp allocations/initialization and tick/control callbacks, wraps successful resource commit/removal, relocates the original RIC owner and replaces its getter, and places adapter code in the isolated image's unused diagnostic-video region. It is not a standalone receiver app delivered by B00E.

| Needed for equivalent physical activation | Established now | Missing under current constraints |
|---|---|---|
| Execute receiver-side adapter code | Emulator boots a deliberately changed application image. | An admitted, supported non-flashing receiver loader/extension mechanism. A QNX head-unit installation cannot itself install these receiver callbacks. |
| Enter the existing graphics context | Native callback wrappers preserve each task's GHS context and use the original renderer. | A supported registration/hook with access to the existing scene objects, resource lifetime and correct render task. A generic separate process would not establish that access. |
| Provide owned state | Before native RIC construction, the modified copy allocates a larger owner and publishes it through a changed getter. | A qualified initialization point or a redesign using a supported extension's own storage. Loading code after the physical owner is already instantiated does not demonstrate that this relocation can be performed. |
| Connect uploads to full-area consumption | Added commit/removal wrappers plus the ordinary render callback implement the connection. | A stock external equivalent or an approved way to install those wrappers. Existing B00E uploads alone only create numeric resources. |
| Select and withdraw the area | The emulator uses one diagnostic START 5c, then autonomous updates and final STOP. | A qualified production activation/arbitration lifecycle. The captured refuel case is not approval for persistent diagnostic selection or every factory interaction. |
| Undo the experiment | STOP restores display state and frees transient resources. | Supported component unload/restoration. STOP does not remove application changes or the application-lifetime relocated owner. |
| Match the physical target | Exact retained008 image and all eight original emulator-input hashes are verified. | Installed-byte identity and target runtime qualification. 408×132 B00E input still exceeds advertised List dimensions. |

The retained [RAM-loader assessment](V3-RAM-LOADER-ASSESSMENT-2026-12-03.md) establishes no supported external program-loading endpoint. Its concrete ELF lead writes core dumps; linked loader/download extents are zero in the tested image, while name-service availability does not establish a loader server. The [extension investigation](HUD-NONFLASH-EXTENSION-2026-12-02.md) distinguishes local object operations/boot initializers from external extension admission. Those conclusions were reused; broad service/provider/loader searches were not reopened.

**This adapter cannot currently be deployed under the unchanged-receiver, no-physical-writes constraints.** The missing capability is supported receiver-side activation and integration, not external pixel generation. If a legitimate volatile extension mechanism is established, it must provide the context, storage, callback and lifecycle access above, or the adapter must be redesigned to its actual contract. Even then, physical testing and activation would require separate authorization. No loader, RAM patch, flash, startup change or vehicle session is authorized or prepared by this result. This is a bounded deployment requirement, not universal impossibility and not a claim that flashing would automatically solve it.

## Reproduction and evidence

### Bounded follow-up verification

Starting at checkpoint `cce23d0fcc4b248afe4c2ee30af44dba920bcc50`, the requested correction was already implemented in engineering commit `d05db6e3b5ce9f60c0fa3245b057098bccfb551b`. The follow-up preserved that adapter and unrelated unpublished activation research. Current adapter source, compiled component, original application and interleaving-verifier hashes match the retained tested identities.

The compiled ARM held-lock schedules were re-executed into a new private directory. Every event and final state matches the earlier successful result, including pending removal, blocked STOP completion, eventual buffer release, combined removal/STOP, restart, neighboring-ID preservation and resource-ID reuse. Four encoded allocations balance four frees; final encoded pointer, owned graphics and pending flags are zero. The first invocation only failed because its new output parent did not exist; no test sequence had begun. The corrected invocation is retained separately.

Independent read-only reanalysis of the original paired evidence again passes 53 uploads, 30 displayed/decoded generations, 24 distinct dashboard images, 161 matching captures and exact restoration of both complete displays. First warning return remains generation 50/frame 19 from request 51, matching the entire uploaded crop. These are rechecks of the saved normally running emulator experiment, not a second physical or paired run. The deterministic lock schedule remains a separate CPU fixture with disclosed graphics boundaries.

Both analyzers now support a new, exclusive review-output path. Repeating a review onto an existing result raises `FileExistsError` and leaves it unchanged. Original acceptance files are not overwritten. Private follow-up receipts are under `outputs/v3-dashboard-contention-review-2026-12-04/`.

The physical activation decision above is unchanged. The demonstrated application changes comprise three TestBmp allocation-size sites, one initialization-length site, two native callback slots, two resource lifecycle call sites, owner construction and getter sites, and the added executable component: **11 changed regions**. A supported non-flashing mechanism would need to admit code and provide equivalent state, upload-lifecycle and render-task integration, plus an unload/restoration contract. No such mechanism is established. STOP releases transient resources and restores the displays; it does not unload the component or undo its application-lifetime owner allocation. The broader activation goal therefore remains unresolved.

See the [tool README](../tools/emulator_picture_selection_008/external-dashboard/README.md). Current controls: `interleavings-release/report.json`, `build-b/adapter-controls.json`. Paired acceptance: `run-a/scene/acceptance.json`, `external-warning.json`, `warning-return-acceptance.json`, `independent-warning-proxy.json`. Original-bug control: `interleavings-baseline/report.json`. The source, failures/controls, raw messages and native observations are retained separately from Git-hosted code.
