# Exact-008 package population and repeated publication

The asset list is writable internal application state, not an immutable table. Executing its native setter twice replaces the source pointers and republishes the list. That does **not** demonstrate an externally admitted writer or repeated package registration: after the fixture consumer finishes its synthetic load plan, the second publication alone does not restart that plan, with the initialization/notification state machine substituted.

## Native source chain

The inspected upstream caller is `0x1829d4 → 0x193f24` (two-byte veneer to `0x193f26`). It obtains the vector through `0x17cf9c → 0x17d2c6`. The builder constructs two local records, each `[source pointer, name pointer, kind]`: kind 1 is the selected memory package, kind 4 is the existing main-package stream. Prior normal-boot execution recorded their concrete values in `outputs/hud-package-api-callers-2026-12-01/native-vector.json`; this is not a newly discovered external source.

The setter clamps the count to 50, copies the three pointer/kind fields into parallel arrays, and, when its initialized flag is set, calls native publisher `0x193f74`. Events are `0x12b` names, `0x12a` sources, `0x12d` kinds, and `0x12c` byte count. Names and sources are application pointers; these events are not a demonstrated network packet format.

Callback `0x2b6fa4` consumes `0x12c`, reads those four cached values through `0x191184`, and enters planner `0x2b70a6`. The planner matches requested names and selects:

| Kind | Registration adapter | Concrete input |
| --- | --- | --- |
| 1 | `0x1b27bc → 0x1ac42c → 0x2fa718` | Memory-stream base pointer |
| 2 or 3 | `0x1b27a0 → 0x1ac3c2 → 0x2fa030` | Copied pathname string |
| 4 | `0x1b2784 → 0x1ac496` | Existing stream object |

All reach ARM facade `0x2e111c`, which gets the manager and calls `0x2e5bf8(manager, owner, stream)`. That registration rejects a different owner than manager field `+4`. It does not itself expose an external endpoint. The adapters notify `0x195ab2` afterward.

The file stream opens its copied path through `0x2fa0e0 → 0x384e40` using `rb`. In the captured normal-boot RAM, the registered file callbacks are open `0x395348`, read `0x394cb0`, seek `0x394bac`, and close `0x395a58`. A path-backed input exists, but no externally writable path or admitted re-registration command follows from that fact.

## Executed experiment

`tools/emulator_picture_selection_008/autonomous-native/verify_package_population.py` executes exact original 008 instructions offline. Private result: `outputs/v3-package-population-2026-12-02/native.json`.

1. Publish one synthetic named memory source and execute the real consumer/planner. Its memory registration adapter receives the expected source pointer.
2. Replace the source pointer and republish the list. The completed plan produces **no second registration**. Its index `+0x13` has reached plan count `+0x10`.
3. Deliberately reset the plan index inside the fixture and execute the consumer again. The second source now reaches registration. This intervention is explicitly internal and is **not** an external refresh API.
4. Execute native memory-stream constructor `0x2fa718`, open `0x2fa764`, read `0x2fa774`, and seek `0x2fa7a8`. After changing the underlying buffer and seeking to zero, the next native read returns the changed bytes. This proves the stream reads its supplied memory; it does not prove a cached bitmap is invalidated or rebound.

Boundaries modeled: TLS, metadata/logging, internal event publication/cache delivery, string comparison, memcpy, and the registration adapter entry. Initial publication state and load-plan metadata are synthetic prerequisites. No package decoding, GPU binding, transport admission, or renderer completion is asserted by this fixture.

## Remaining external boundary

The normal caller checks flag `0x00c7ff00` before regenerating the vector, and clears it after publication. A bounded literal-reference scan found its reads/clear in that caller, not an externally reachable setter. This is not a whole-program proof of absence: derived-pointer writes or indirect dispatch are outside that scan.

A usable non-flashing delivery route still needs a concrete admitted writer for memory/file package content and an admitted operation that makes the relevant resource consumer reopen/reload it. The native list setter and mutable memory stream supply internal capabilities, but neither establishes those external operations. Do not equate copying a pointer into an emulator fixture with delivering an asset from the head unit.

No physical receiver, installed V1/V2, or original firmware image was changed.

### Notification scope correction

`0x195ab2` is a state-machine interface, not merely a notification logger. With its first argument nonzero, `0x1b1166` sets its separate application-initialization state at `+0x74` to 1. Calls with zero advance initialization; state 1 calls `0x1b10ac → 0x1ac0fe → 0x2eb3a4`, followed by `0x1ac4c2`. The registration adapters request that transition using `(1, 0)`; the asset planner subsequently calls it with zero and a wait argument.

The fixture deliberately substitutes this entire state-machine boundary and intercepts the registration adapter before it executes. Accordingly the repeated-publication result is limited to a completed synthetic load plan. It must **not** be presented as proof that the fully initialized receiver cannot refresh packages, or that downstream provider notifications cannot reload a bitmap. Completing those notifications is a distinct experiment owned by the main investigation.
