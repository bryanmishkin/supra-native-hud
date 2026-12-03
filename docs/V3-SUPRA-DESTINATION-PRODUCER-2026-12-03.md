# Supra008 destination producer: action and callback closure

## Result

The exact Supra008 statechart and its identified animation/timer callback families do not supply the missing `0x1EE` destination publication. This is a finite, reproducible closure of these concrete producer candidates, not a claim that every receiver interface has been exhausted.

The new evidence is:

- All 1,397 referenced nonnull action entries were traced, including their helper calls. Their 59 distinct HMI publication sites have resolved signal IDs; none is `0x1EE`.
- The state engine's indirect switch has five bounded targets. Its indirect action dispatch resolves to the same 1,397 entries, and its indirect guard dispatch resolves to all 129 guards. The guards contain no publication calls or unresolved indirect transfers. Guard `0x30` reads signal `0x220` through `0x191184`.
- Deferred callbacks and timer callbacks were executed through their actual native registration and dispatch functions using copied initialized RAM. They queue statechart events, drain correctly, and do not publish the destination.
- All 24 concrete callers of the separate mode-2 animation API were classified. Their fixed callbacks belong to animation restarts, `KIListCarousel3D`, or `SliTsm`. The only HMI signal reached in their bounded callback graphs is `0x10F`, not `0x1EE`.
- All three animation-provider virtual sites were resolved from initialized RAM to `Candera::DefaultAssetProvider`. Nine native lookups returned actual `Candera::AnimationPlayer` objects through its existing animation cache. They did not publish the destination or reveal an external registration operation.
- The other literal `0x1EE` communication descriptor has a NULL receive handler. Native dispatch returns without publication; its existence does not establish an external selection command.

No external destination-selection experiment is justified by these newly closed edges. The broader cross-platform comparison and externally admitted Mid graphics tests are documented separately.

## Inputs and scope

Exact application: private `outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin`, mapped at `0x10000`.

SHA-256: `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`.

Initialized snapshot: private `outputs/hud-initialized-state-2026-12-01/normal-ram.bin`, RAM base `0xC60000`.

SHA-256: `c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a`.

Only independent local CPU fixtures used the snapshot. Original firmware and snapshot files were read, not changed. This investigation did not boot the shared emulator, contact the vehicle, or modify installed V1/V2.

The previously completed direct-publication census, generic numeric publication fixtures, destination injection, and capture ordering tests were not repeated. The branch census was compared with the old census to prevent presenting old edges as discoveries. The 73 direct callers of `0x1911FE` were already covered by that earlier work.

## Exact destination context

The known subscriber remains `0x2B7ECC`, registered for signal `0x1EE` by `0x2B7E90`. Its destination setter is `0x2B8B9E`. Existing evidence establishes that value 1 requests HUD destination 0 and value 2 requests cluster destination 1. This report searches for a real producer upstream of that subscriber; it does not invoke the subscriber as a substitute for external reachability.

## Complete chart tables and dispatch

The parser validates 10,052 transitions and the 1,468-slot action table at `0x615314`. All 1,397 nonnull entries are referenced; the other 71 slots are null. There are no dormant nonnull slots hidden inside this validated table.

| Dispatch | Resolution |
|---|---|
| `0x2A8B0A`, TBH | Table `0x2A8B10`, index bounded to 0–4; targets `0x2A8B1A`, `0x2A8B74`, `0x2A8CBE`, `0x2A8D0C`, `0x2A8D32` |
| `0x2A5D64`, BLX | Action table `0x615314`, all referenced entries independently traced |
| `0x2A8BFC`, BLX | Guard table `0x615110`, all 129 entries independently traced |

The CFG traversal follows both sides of conditional branches and drops register constants when paths disagree. Calls beyond its declared regions remain named boundaries. It does not interpret data following a branch as instructions.

## Registered callback execution

### Literal action `0x2BB`

Entry `0x2A722E` calls `0x1A7232 → 0x2A5B04 → 0x2A5E7A` with event `0x1EE`. That value is the statechart event `evBc_FadeOutCbk`, not the HMI destination signal with the same number. The action is used by transitions 5243 and 5244 in `BcRole_GrpFading`.

The new native test lets `0x1AAF48 → 0x1AAE70` install callback `0x2A5C73` into the actual deferred-callback array. Native dispatcher `0x1AAEE2` invokes the installed pointer at `0x1AAEF4`; callback `0x2A5C72` drains the queue and deregisters itself through `0x1AAF64`. The test did not write a callback pointer.

Result: queue count returns to zero, callback slot becomes empty, no HMI publications, destination remains `00`. Only three logging calls were substituted. Dispatch was deliberately bounded to this actual registered slot, so this is not a claim of complete task timing or graphics execution.

### Timer action `0x238`

Entry `0x2A6E34` obtains its delay from the unaltered snapshot and registers a one-shot timer through `0x1AB2F0`. Native registration installs callback `0x2A6027`, delay 53 ticks, in timer slot 3. The test advances time with the original tick function `0x1AB2B2`, then invokes native expiration processing `0x1AB200`.

The actual indirect call at `0x1AB24A` reaches `0x2A6026`, which queues statechart event `0x88`. Deferred registration and native dispatch then drain that event. Cleanup leaves the timer inactive, its owner handle `FF`, the deferred callback slot empty, and destination `00`. There are no HMI publications. Only three logging calls were substituted.

Across all generated actions, the callback arguments are fixed:

| Native helper | Coverage | Fixed argument |
|---|---:|---|
| Deferred registration `0x1AAF48` | 679 action roots | `r0 = 0x2A5C73` |
| Timer registration `0x1AB2F0` | 47 action roots, 141 action/site pairs | `r3 = 0x2A6027` |
| Animation start `0x1B1626` | 650 action roots | `r3 = 1`, event-observer mode |

## Animation ownership and all 24 mode-2 callers

Generated actions use mode 1. That observer's vtable is `0x520064`, and slot `+0x4C` is `0x1B0FC3`. Native completion follows `0x2D2EFC → 0x1B0FC2 → 0x197788 → 0x1A0A9C → 0x2A5E7A`: load the nonzero 16-bit event from user data and enqueue it. This is not a generic callback pointer.

Mode 2 really exists. Vtable `0x5200B4` selects `0x1B1016 → 0x1986A4`, whose final operation is `BX r0`. Its separate wrapper is `0x1985B8`, and all 24 direct callers were followed to their callback sources:

| Caller site(s) | Callback ownership and result |
|---|---|
| `198568` | Replays callback stored in deferred animation row `+8`; the row was filled by `1985EE` from the original caller's argument. No new pointer source. Replay is gated by signal `154`. |
| `225C68` | Fixed callback `225C54`, stops/restarts animation `63` |
| `24A534`, `24A542` | Fixed self-restart callbacks `24A52A`, `24A538`, animations `5A` / `59` |
| `24D858`, `24D866` | Fixed self-restart callbacks `24D84E`, `24D85C`, animations `60` / `5F` |
| `23B570`, `23B594`, `23BBBE`, `24A5CE`, `24D8F2`, `2545D2`, `255F14`, `25982E` | NULL callback |
| `23ECF8` | Fixed `23E568` / `23E57C`, or NULL; `KIListCarousel3D` completion |
| `23ED30` | Fixed `23E590` / `23E5A4`, or NULL; `KIListCarousel3D` completion |
| `29500E`, `295044`, `29508A`, `2950D2` | Fixed `29450E`, `294522`, `294536`, `29454A`; `SliTsm` animation lifecycle |
| `29531E`, `295354`, `295386`, `2953BA` | Fixed `29455E`, `294572`, `294586`, `29459A`; `SliTsm` animation lifecycle |

Actual initialized object ownership was verified from RAM and native type information:

- `KIListCarousel3D`: instance table `0x23A0E10`, vtable `0x59F628`; both initialized instances carry type name `Hmi::Widgets::KIListCarousel3D`. Its fixed completion callbacks select instance 0 via `0x23F9BC`. Their work restarts the named animation or updates four list properties through bounded getters/cache lookup and a 24-byte copy.
- `SliTsm`: instance table `0x23A49BC`, vtable `0x60507C`; both initialized instances carry type name `Hmi::Widgets::SliTsm`. Fixed completion callbacks select instance 0 via `0x2960A0`. Their work clears animation flags, restarts animations, and manages a timer.

The `SliTsm` callback `0x294522` reaches `0x1AADC0`, whose two publication branches both use signal `0x10F`. Its nested timer registration at `0x2951CA` supplies the fixed callback `0x294509` for 25 ticks. That callback calls `0x1AADC0(0)` and therefore clears `0x10F`. No callback in these bounded graphs publishes `0x1EE`, and none contains an unresolved indirect transfer after the finite tables/callbacks above are resolved.

## Communication descriptor with the same number

Communication descriptor `0x1EE` is at `0x4937E8`, obtained from table `0x490998` with 24-byte records. Its serializer is `0x1526D4`; its receive-handler field at `+0x10` is zero.

Native deserialized-message dispatch `0x1426F0(0x1EE, input, 2)` was executed using the original initialized snapshot, with communication enabled already. The path reaches `0x14270C` with a null handler and returns at `0x142720`; it does not fall through to a hidden publisher. There were no substituted calls, HMI publications, or destination changes. This is not an external transport test, and sending an invented wire descriptor is not warranted.

## Resolved provider edge and remaining scope

The ten helper kinds reached by generated actions are now distinguished:

| Helper | Classification |
|---|---|
| `191184` | Copies existing signal data to caller output; not a publication primitive |
| `1Aaf48` | Finite deferred callback registration; actual action callback and cleanup executed |
| `1Ab2F0`, `1Ab36E` | Timer registration/stop; exact generated callback and expiration/cleanup executed |
| `1Ab072` | Bounded string comparison |
| `3A5B1C` | ARM integer-division helper |
| `2De392` | Logging; explicitly substituted in the two scheduler fixtures |
| `1B1626` | Named animation start; both observer modes and all concrete mode-2 callback sources classified |
| `1B18FC`, `1B19AE` | Named animation property setup / stop; their shared provider slots resolve to the same native animation lookup below |

The three address-resolvable provider calls were followed, rather than left as unknown virtual dispatch:

| Runtime ownership | Exact initialized value |
|---|---|
| Application singleton | `0x2393F90` |
| Application `+0x40` provider | `0x29CE6C8` |
| Provider `+0x1C` vtable | `0xABF634`, `Candera::DefaultAssetProvider` |
| Sites `1B1688`, `1B194A`, `1B19F6` | All select vtable `+0x44` → ARM `0x2E9E70` |
| Native target | Adds provider `+0x34`, then branches to `0x2F99A8` |
| Actual cache | `0x29CE6FC`, vtable `0xABC8F0`, typed `CffCachingAssetProvider` of `Candera::AnimationPlayer` |
| Cache package source | Asset kind 0, package manager `0xD12A80` |
| Cache miss | Existing named package lookup `0x2E5B10` |
| Cache failure-removal virtual slot | `+0x0C` → `0x2E86B4` |

Nine bounded native calls to the resolved getter returned real initialized `Candera::AnimationPlayer` objects for animation IDs `63`, `5A`, `59`, `60`, `5F`, `93`, `94`, `97`, and `98`. These include CBS waiting, cluster/HUD voice-control waves and waiting worm, and cluster/HUD speed-limit pulse-in/out. The names come from the native ROM catalog at `0x514A90`, not an uploaded callback address.

All nine were native cache hits. There were no HMI publications, no package admission, and destination remained `00`. The only substituted calls were nine lock and nine unlock operations (`0x384DB4`, `0x384DF0`) for this independent CPU fixture. The cache-miss/package path was classified from native code rather than re-running an already completed package-loading experiment.

This resolves the finite provider slot as an **existing named animation dependency**, not a newly discovered destination producer or external resource-replacement handler. It leads back to the already studied package manager. It does not establish that all possible receiver providers or mutable objects are equivalent, nor that receiver-wide external admission is impossible.

There is no remaining unidentified callback pointer among the 24 concrete mode-2 callers, the 1,397 chart actions, or the 129 guards, and no unresolved initialized owner for the three provider lookup sites. No new external prerequisite was found within this finite edge.

The destination-specific discriminator remains the exact native state: a candidate external operation must cause an actual producer to publish signal `0x1EE` (or otherwise write its byte at `0x2392455`) and then reach subscriber `0x2B7ECC → 0x2B8B9E`. Internal lookup success, mode-2 callback support, or a same-number communication descriptor does not meet that discriminator. This report provides no such candidate external operation; repeating those closed tests would not resolve it. New evidence of a registered upstream producer or a different actual provider owner would justify reopening the corresponding route.

## Reproduction and saved evidence

From the workspace root, use `work/analysis-venv/bin/python` with these scripts in `work/supra-native-hud/tools/v3_destination_20261203/`:

```text
action_publication_audit.py --root . --output outputs/v3-destination-producer-2026-12-03/action-publication-audit.json
verify_literal_action.py --root . --output outputs/v3-destination-producer-2026-12-03/literal-action-native.json
verify_registered_callbacks.py --root . --output outputs/v3-destination-producer-2026-12-03/registered-callbacks-native.json
callback_ownership.py --root . --output outputs/v3-destination-producer-2026-12-03/callback-ownership.json
resolve_animation_provider.py --root . --output outputs/v3-destination-producer-2026-12-03/animation-provider-native.json
```

All five completed successfully. `callback_ownership.py` consumes the action graph, validates fixed callback arguments, validates both native widget type names, enumerates all 24 mode-2 callers, and asserts that the only callback-graph publications are signal `0x10F`. `resolve_animation_provider.py` records the actual provider/cache ownership and performs the nine native cache lookups.

Raw application bytes, RAM snapshots, and detailed private outputs remain outside Git. The scripts and this report are suitable for the repository; private JSON evidence is retained under `outputs/v3-destination-producer-2026-12-03/` for the established Drive backup.
