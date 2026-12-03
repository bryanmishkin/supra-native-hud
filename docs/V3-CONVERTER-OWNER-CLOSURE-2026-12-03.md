# Supra008 retained bitmap converter: caller and owner closure

## Decision

**No additional actual external owner of this conversion path was established.** The single upload handler is installed in GuidanceService, ListService and their base RicService table. The initialized runtime binds only the two derived services, to GuidanceApplication and ListApplication. Both exclude type 11, and both concrete resource allocators lack a type-11 pool. The base class is not a third registered application.

This closes the remaining caller/owner coverage question for converter `0x2BC4A6` and type-11 branch `0x2BC4F8` in the retained Supra008 application/runtime. No newly justified external test was identified or sent. **No stock external full-area 408×132 Supra route has been demonstrated. The current investigation has reached a feasibility decision under the unchanged-receiver constraint.** The reviewed evidence supplies no other specific Supra candidate with an actual ingress, owner, admitted resource and concrete full-area consumer ready for execution.

This is not universal mathematical impossibility, proof over every possible runtime configuration, or evidence that modifying firmware would automatically solve deployment. A hypothetical unknown interface is a limitation, not an actionable candidate.

## Inputs and work performed

The checkout was clean at checkpoint `846c178e8baec07e4a01c78f281f352c0ae2a112`, following engineering commit `53bf09755bd368df402982fa6b9c8fa7cd4d6425`; no subsequent work was present at the start.

Prior admission reports use synthetic service objects and did not contain this complete initialized owner accounting. The new work was a **read-only** caller, constructor, registration and snapshot audit. Existing admission tests and the paired Supra rejection were reused, not rerun. No emulator boot, debugger/native call, upload or vehicle connection occurred this turn.

| Private input | SHA-256 |
|---|---|
| `outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin`, native base `10000` | `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e` |
| `outputs/hud-initialized-state-2026-12-01/normal-ram.bin`, base `C60000`, 87,687,168 bytes | `c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a` |

Private `outputs/v3-converter-owner-2026-12-03/owner-audit.json` records input hashes, matched edges, native class names, initialized pointers, reused results and bounded instruction contexts. Reproducer: [audit.py](../tools/v3_converter_owner_20261203/audit.py).

## Caller and table census

The entire exact application section was scanned for immediate ARM/Thumb branches and stored addresses, using the corrected existing decoder. Matching sites were inspected in context; a raw address match was not treated as a runtime owner. Addresses in this report are hexadecimal.

| Target | Direct incoming sites | Stored references |
|---|---|---|
| Converter `2BC4A6` | **One:** `1A9C22`, inside upload handler `1A9BE2` | None |
| Type-11 branch `2BC4F8` | Internal conditional `2BC4D8` | None |
| Type-11 byte copier `2BC1FA` | Internal converter call `2BC514` | None |
| Upload handler `1A9BE2` | None; virtual dispatch | Exactly `51ABF0`, `51ADC4`, `51AF84`, storing Thumb pointer `1A9BE3` |
| Application binder `1A9858` | Exactly `1A7742`, `1A7768` | None |

The handler references are slot `+24` of vtables `51ABCC` (GuidanceService), `51ADA0` (ListService), and `51AF60` (RicService). The retained RAM has one matching derived service instance each and no base-service vtable instance. Base constructor `1A9712` has only two callers, from derived constructors at `1A829C` and `1A9014`; no independent base-service factory or registration was found in this census.

## Registered ingress and initialized ownership

These are actual initialized objects, not permissive substitutes or client-name variants.

| Boundary | Guidance | List |
|---|---|---|
| Registered service / method | **B006 / 3** | **B00E / 3** |
| Framework server | `E8A7AC` | `E75E24` |
| Server `+88` vtable | `502B80` | `5028B4` |
| Framework slot `+54` | `15E849` | `15DFC1` |
| Registered service global | `F23A84 → 205471C` | `F23A78 → 2054790` |
| Service class / vtable | `Ric::Services::GuidanceService` / `51ABCC` | `Ric::Services::ListService` / `51ADA0` |
| Service `+60` application | `2054818` | `2123790` |
| Application class / vtable | `Ric::Application::GuidanceApplication` / `619CC0` | `Ric::Application::ListApplication` / `61A32C` |
| Primary predicate `+34` | `2BB14D`: kinds **1/2/3/7** | `2BBD19`: kinds **1/3/7/10** |
| Application `+114` controller | `2054A90`, GuidanceDataManager / `61AF38` | `2123A08`, ListDataManager / `61B494` |
| Controller allocation `+5C` | `2BF07D`, same four kinds; 11 returns null | `2C0F17`, same four kinds; 11 returns null |
| Controller generic lookup `+44` | `2BEEC9 → 2C0144` | `2C0DF3 → 2C160C` |
| Consumer interface at app `+274` | `2054A8C`, vtable `619DE8` | `2123A04`, vtable `61A41C` |

The saved live six-service registry identifies B006 and B00E at these addresses. The older contiguous RAM has the same registry header (vector `3A50390`, count/capacity 6), but **its vector payload is zero**. Membership therefore comes from the separate saved live registry read, not those zero bytes. Server vtables, callback globals, applications and consumers are read directly from the older RAM. Both connection flags are zero in that pre-client snapshot; external availability comes from registration and prior transport evidence, not those flags.

Common method-3 parsing reaches framework virtual call `163D44`, slot `+54`. Guidance wrapper `15E848` and List wrapper `15DFC0` load their registered service globals and dispatch service slot `+24` at `15E86A` / `15DFE2`. Both resolve to `1A9BE2`. It obtains the connected application through `1A9886`; `1A9BFE → 2B9B26` invokes that application's predicate. Rejection returns `28` before `2B9F60` invokes allocation and before `1A9C22` reaches conversion.

The concrete allocators independently restrict ownership: `2BF07C..2BF0B2` branches only to Guidance's four pools; `2C0F16..2C0F4C` only to List's four. Retaining type-11 conversion code does not add a resource pool to either owner.

## Construction and registration chain

Manager constructor `1A75E0` builds the fixed pair at initialized manager root `2054718`:

| Member | Constructor | Sole direct call site |
|---|---|---|
| `+4` GuidanceService | `1A8250` | `1A762E` |
| `+78` ListService | `1A8FC8` | `1A763C` |
| `+100` GuidanceApplication | `2BAF86` | `1A7662` |
| `+CF078` ListApplication | `2BBB20` | `1A7670` |

None of those constructor entries has a stored function-pointer reference in the scanned image. Guidance writes its application vtables at `2BB082/2BB086`; List at `2BBC1C/2BBC20`. Final pointers agree with initialized RAM and native class metadata.

Startup `1967F4..196806` obtains the manager, runs initialization `1A7728`, then attachment `1A77F0`. Initialization binds the fixed app members through `1A9858` at `1A7742/1A7768`. The binder initializes an empty binding; it is not an externally requested application replacement. The prior binding tests verify that connection identity strings do not overwrite the existing app.

Attachment registers Guidance through `15E1C4` at `1A77FA` and List through `15DAAC` at `1A7806`. The only other direct callers are withdrawal at `1A7844/1A784C`, passing null. Registration installs the service globals used by the wrappers above. This accounts for the relevant wrappers and virtual references without inventing another owner from the base vtable.

## Getters, consumers and display scope

Guidance getter slot `619DE8+E4` holds `3930F1`: shared ARM error placeholder `3930F0`, calling `392DD0` with error 13. It is not a successful type-11 getter. **List has no corresponding `+E4` getter slot:** its interface ends at `+B8`, followed by type information. Applying Mid's offset beyond List's table would misidentify unrelated bytes as a function pointer.

Seven real aggregation objects bind to these same applications:

| Application | Aggregation class suffix | Initialized object |
|---|---|---|
| Guidance | `HmiAggrNaviState` | `23A5B80` |
| Guidance | `HmiAggrNaviInfoEvents` | `242A590` |
| Guidance | `HmiAggrNaviDtm` | `23A5C00` |
| Guidance | `HmiAggrNaviLaneGuiding` | `23A5C70` |
| Guidance | `HmiAggrNaviComRoad` | `23A5E88` |
| List | `HmiAggrKIList` | `21F22C0` |
| List | `HmiAggrKIListNotificationIcons` | `2383AA8` |

For each, `+4` interface and `+8` application pointers resolve to the owners above; native type information identifies the class. These are not independent resource owners. **No type-11 consumer, HUD destination or geometry is established** because admission and allocation fail upstream.

Already demonstrated different resource kinds remain bounded:

- Guidance ordinary bitmap: **230×36** V2 HUD area; installed V1 layout uses 150×36. Not remeasured this turn.
- List ordinary bitmap: a 408×132 source decodes, but `HmiWidgetKIListHud2D` draws it in **28×28**. Actual path: `2B12A0 → 2B2F10 → 2B365E → 257F4C → 2D4860`, scaling callback `257C03`. See [measured table evidence](HUD-B00E-RECEIVER-BINDING-2026-11-30.md).
- List type 10 composite text is an existing popup representation, not the named composite provider or Mid's type-11 bitmap. It supplies no new full-area test.

## Reused evidence, remaining limits and feasibility

- `native-admission-report.json`: 259 predicate inputs per application, exact admitted kinds, type-11 status 28, no conversion/publication calls in rejection fixtures. New work establishes their association with real initialized owners.
- `hud-application-admission-2026-11-30/report.json`: ten admission and two binding cases; passed and exact hash verified.
- `supra-admission-05/video-result.json`: five correlated paired transactions; actual method-3 envelope 81/code 28; absence before/after; cleanup acknowledged. The expected rejection remains in its error list, not rewritten as successful rendering.
- `v3-stock-service-registry-2026-12-02/scene/service-state.json`: six actual services. The [completed Track C audit](V3-TRACK-C-CLOSURE-2026-12-02.md) accounts for the other enumerated methods; none is another upload owner in this census.

All concrete upstream virtual edges in the resolved registration → service → application → allocation chain have initialized targets. There is no remaining **identified unresolved indirect edge in that chain** to execute. This does not exhaust computed addresses, configuration-dependent allocations, unrelated IPC, or post-admission drawing calls throughout the whole receiver. The no-instance result is limited to retained RAM plus the constructor/registration evidence. Bounded instruction contexts may include adjacent data; unrelated words are not additional function entries.

Named-provider work still lacks an external producer; internal loading capability is not an ingress. The known video transport reaches the cluster, and the concrete Supra destination-producer candidates were [closed separately](V3-SUPRA-DESTINATION-PRODUCER-2026-12-03.md). Completed Mid/High/RR comparisons do not register another Supra owner. Those limitations provide no new candidate satisfying ingress + owner + consumer + a specific executable unresolved condition. No upload-order, selector, client-name, forced destination or predicate-patching experiment is justified by this audit.

## Reproduction and preservation

From the workspace root, with private inputs restored:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/v3_converter_owner_20261203/audit.py --root . --output /absolute/new/owner-audit.json
```

The script passed all caller, table, initialized-owner and retained-evidence assertions. Python syntax, local document links and whitespace checks pass. All eight protected original firmware/runtime hashes match the previous preservation manifest; the new private `original-integrity.json` records the comparison. No installed-file recheck is implied: the vehicle was not contacted.

The script never executes receiver code. Source, report and ledger are versioned; original firmware, profiles, RAM and private instruction evidence remain outside Git. V1/V2 and startup files were not edited. The vehicle remained disconnected; no physical receiver test, patching or flashing occurred.
