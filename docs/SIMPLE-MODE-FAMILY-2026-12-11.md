# Daily / Sport / Track design handoff — 11 December 2026

Owner's requested direction: one consistent simple visual family, with a fixed
central speed position and increasing information density. These are planned
presets, not newly implemented menu controls or measured physical layouts.
Keep this work separate from the optional-sender qualification/upgrade package.

| Preset | Content | Alert trigger |
| --- | --- | --- |
| Daily | Central speed digits | User chooses **Posted speed limit** or **Custom speed** |
| Sport | Same central speed, distinct configurable color; red/orange suggested | Existing configured shift RPM; speed does not determine the shift alert |
| Sport 2 | Central speed and a uniform-height horizontal tach above it | Tach/speed composition flashes white at configured shift RPM |
| Track | Sport 2 composition plus four/five configurable metric fields below | Same RPM shift behavior; optional fields must not stall RPM |

The owner's initial preference to wait for posted-limit access was superseded
by the explicit request to offer **both** posted-limit and custom-speed choices.
Do not silently substitute one for the other. Show the custom-speed value only
when Custom speed is selected. If Posted speed limit is unknown, invalid, stale
or not qualified, suppress its alert rather than inventing a limit. Current
speed can remain visible if its own source is valid. Existing legacy views and
preferences must remain available; no silent migration of the installed view.

Daily's speed alert and Sport's RPM alert have separate labels, thresholds and
state. Reuse bounded flash cadence/hysteresis where applicable. RPM source-age
checks and immediate shift response are independent of how slowly numeric speed
or another optional metric changes. Do not rescale the tach when shift RPM is
changed. The tach-above-speed arrangement is the initial recommendation; the
owner also illustrated a through-speed alternative. Do not obscure the digits.

Suggested menu organization: **Mode**, **Alerts**, **Appearance**, and Track-only
**Data fields** within the existing native page constraints. Scope every setting
to the selected mode. No unrelated global settings should appear active merely
because a particular preset exposes them.

## Available-data inventory checked

The existing selectable set is RPM, boost, HP, torque, manual gear, oil
temperature, coolant temperature, module voltage, road speed and atmospheric
pressure. Qualification differs by source; see the [metric evidence
inventory](PUBLIC-2.1-METRICS-2026-12-08.md) and [factory-route
correction](FACTORY-METRICS-FIX-2026-12-09.md). A supported candidate in a table
is not automatically a sampled/decoded production value. Tyre data in the
owner's sketch is illustrative and has not been added as a qualified metric.

**Posted speed-limit candidates already exist in our retained inventory.** The
19 November report identifies `CPxyCANDevicesDriverAssistance` properties
`CActualSpeedLimitRecognition` and `CNextSpeedLimitRecognition`. This turn
rechecked the pinned native HMI (`fe770d19…`) and found both defined 68-byte
vtables, at `0x39b6610` and `0x39b65c8`, respectively. The private inventory
receipt pins the full input and symbols; no new car data was collected.

The **Actual** property is the concrete candidate for a current recognized
limit. **Next** is a distinct upcoming-limit candidate; it must not silently
become the current threshold. Existing retained work has not yet established
their usable head-unit publication, payload units, validity/unknown states or
freshness in our client. The current inventory gives a specific trace target;
it does not establish a working source or show the source is unavailable.

The receiver's separately tested nine-byte SliTsm input includes digits, units
and presentation flags. That is native receiver input evidence, not proof that
our head-unit client receives the posted limit. Reuse those findings rather than
repeating a speed-sign rendering experiment.

Next source check: trace the two retained property vtables to their decoder and
registration/owner; identify the current-limit payload, units, unavailable and
update behavior; compare any original retained payloads before planning a new
car read. No diagnostic scanning or vehicle operation is implied by this note.

## Geometry and reuse

The stock custom area remains 230 × 36. The hand sketch is relative placement,
not a larger drawing surface. Track's three levels need a pixel-fit/readability
check; do not squeeze five fields in merely to match the sketch if four remain
legible. Keep simulated examples labeled.

The separate `horizontal-bar-comparison` worktree at `66fe362` already has an
offline-tested **Horizontal bar + gear** renderer/menu as style 9. Reuse its
geometry/palette evidence where appropriate, but it is not this speed-centered
family and must not be silently merged or overwritten. It also needs a matched
rollback treatment for style 9. Installed 2.2 and its settings remain unchanged.

[Existing speed/limit leads](MOST-CANVAS-LIVE-2026-11-19.md) ·
[Receiver sign-input scope](HUD-FULL-AREA-ACCEPTANCE-2026-11-30.md).
