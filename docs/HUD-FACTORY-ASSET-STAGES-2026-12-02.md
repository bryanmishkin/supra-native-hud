# Factory named-asset stage lifecycle — 2 December 2026

A distinct native lifecycle has been executed: the factory asset-plan initializer can reset the original two-part plan and make its source-registration adapters run again. The plan's normal stage events advance loading but do not restart a completed plan. This is not an external named-package admission interface.

## Native source and event chain

Initializer `0x2b7376` installs the original plan at `0x619444`, count 2, with names `Asset_Target_part_init.bin` and `Asset_Target_part_main.bin`. It resets the index and timer state and registers callback `0x2b6fa4` for internal events `0x12f`, `0x12c`, `0x153` and `0x12e`.

The callback consumes the previously documented source/name/kind arrays on `0x12c`. Its `0x153` branch reads a byte stage value and stores it at planner state+1, unless it equals the compiled sentinel 255. Zero stage invokes the planner directly; a nonzero accepted stage logs the change and then invokes the same planner. `0x12e` invokes the planner. The planner requires requested stage equal to its current plan index. At or beyond plan count it publishes a completion stage; it does not reset the index.

The application scheduler publishes internal `0x153` at `0x1b149c` after obtaining a byte result through its local context interface (`context+0x44`, virtual slot+0x1c). This is native application state, not a wire command. The superficially similar external enum `0x153` is rejected by the actual mapping routine `0x3fdc66`, which returns false and leaves the output sentinel untouched.

## Executed bounded fixture

`verify_asset_stage_events.py` executes original exact-008 instructions:

- Real native initialization and source publication register the init source.
- Internal stage 1 advances the plan and registers the main source.
- Internal stage 2 completes the plan.
- Subsequent stages 0, 1, 2 and 255, each followed by `0x12e`, do not add registrations.
- Calling the real native initializer, then publishing the source list and advancing stage 1, causes both registration adapters to run again. No direct manual index reset is used in this test.

The original plan names and subscription code execute; source pointers are synthetic owned fixture values. TLS, logging, internal cache/publication delivery and registration-adapter boundaries are modeled. Timer scheduling is explicitly substituted with an unavailable timer handle. No package parser, owner replacement, previous-package removal, observer graph, GPU, complete application restart or external service executes. Repeated adapter calls must not be described as successful package replacement: manager ownership and duplicate-name priority still require the real registration lifecycle.

## Upstream initialization ownership

A bounded immediate-call and literal-pointer trace finds:

`0x182a9a → application initialization 0x193ca8 → wrapper 0x194cf0 → initializer-table walker 0x1aab10 → table 0x614784, entry +0xdc → 0x2b7376`.

The table walker iterates linked callback pointers until a zero terminator. This is the application's initialization collection, not a discovered external service registry. No admitted runtime command to select this initializer or supply different source arrays was found. The scan does not prove all indirect callers absent.

## Evidence and boundary

Private reports: `outputs/v3-factory-named-lifecycle-2026-12-02`, including stage transitions, actual subscription values, mapping rejection, caller candidates and table references. Source: `tools/emulator_picture_selection_008/factory-named-lifecycle/verify_asset_stage_events.py`.

The result establishes an actual native reconstruction prerequisite and narrows the stage-event behavior. It does not meet V3 external admission or continuous full-area rendering. Original firmware, installed V1/V2 and physical vehicle state were untouched.

## Follow-up: concrete receiver SOME/IP service registry

This is a code-backed inventory of one actual receiver manager, not a string search presented as universal absence of an interface. Original exact 008 code remains unchanged.

The startup function at `0x15c858` constructs manager `0xe9f248` through `0x17530c`, passing capacity 6. The admission helper `0x17552c` uses object offsets `+0x20` (pointer-vector base), `+0x24` (count), and `+0x28` (capacity). It rejects duplicate object pointers, bounds the insertion by capacity, increments count, and reads the registered service ID and instance from the service object at `+4` and `+6`.

| Service | ID | Original constructor | Admission site |
|---|---|---|---|
| EnhancedTestabilityService | `0101` | `4059a2`, ID store `4059c2` | `405584`, called through `15cb20 → 405500` |
| RICServiceList | `b00e` | `15dad6`, ID store `15daf6` | `15cb28` |
| RICServiceGuidance | `b006` | `15e1ee`, ID store `15e20e` | `15cb30` |
| DisplaySink | `b009` | `15d5d4`, ID store `15d5f4` | `15cb38` |
| ConsumptionHistory | `b00a` | `415f18 → 4249de`, ID store `4249fe` | `15cb40` |
| KombiInterface_2 (platform 2) | `b011` | `418a78 → 4210bc`, ID store `4210da` | `15cb68` |
| KombiInterface (other platform ≤15) | `b005` | `4162d0 → 41d6c4`, ID store `41d6e2` | `15cb78` |

The final two rows are alternatives, not simultaneous entries. `405500` constructs/registers EnhancedTestability before the four unconditional calls and platform-dependent call. Consequently the normal platform branches fill six slots; an out-of-range platform value leaves five. This accounts for the seven identified generated stub classes without inventing an eighth resource-transfer endpoint.

### Native bounded verification

`tools/emulator_picture_selection_008/factory-named-lifecycle/verify_service_registry.py` executes original `17552c` and the original initializer segment `15cb24..15cb9e`. Platform values 2, 1 and 16 produce respectively the expected six, six and five service entries. Duplicate insertion is rejected without increasing count. Evidence: `outputs/v3-factory-named-lifecycle-2026-12-02/native-service-registry.json`.

Fixture boundaries are explicit: service objects and their constructor-derived IDs, the manager vector, and capacity are initialized by the host; the platform getter and logger are substituted. The preceding EnhancedTestability admission is reproduced through the real admission helper with a relocated fixture object. The entire startup, constructors, network sockets, parser dispatch, external upload and named-asset binding are **not** exercised by this test. Static disassembly records are `receiver-registry.json`, `receiver-constructors.json`, and `testability-registration.json`; raw linear disassembly includes literal pools and must not be treated as an all-instruction control-flow listing.

No separate DXS/PIA/Map/VRS upload service is registered in this initializer. This does not establish that their data cannot arrive through a different IPC mechanism or an existing service's methods. It also does not establish a connection from the head-unit DXS adapters to TestBmp's named provider. The separately investigated HU DXS transport and the receiver's existing service method dispatch remain distinct evidence requirements.
