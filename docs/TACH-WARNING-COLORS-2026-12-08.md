# Restore tach warning bands and add independent colors

The three new layouts introduced in `78c6874` applied the base tach color to every segment. The older renderer in `src/tach_bitmap.cpp` colored the final six segments amber, orange and red. This was a layout regression, separate from the later correction that separates maximum RPM from the shift-light threshold.

The offline public2.1 candidate restores three two-segment warning bands in **Wave, Converge and Orbit** and adds **Media/Radio → Performance HUD → Tach warning colors**. Each band has all13 existing color choices. Defaults are Amber, Orange and Red. These use the current named palette RGB values (255/170/55,255/115/40,255/70/70); they restore the progression, not the old renderer's exact RGB triples.

## Behavior and preferences

- Base tach color controls the first18 of24 logical segments. Warning bands1/2/3 control segments18–19/20–21/22–23. Converge retains its existing symmetric paired-segment fill; Orbit retains its existing arc geometry. No new geometry or trigonometric sampling runs per frame.
- Unfilled segments retain the existing one-seventh dimming. Warning locations follow the full tach range (currently7,000 RPM), independently of the configured shift-light RPM. They remain present with the shift light disabled.
- The separate shift lamp/brackets and Orbit's active amber arc indication keep their existing enable, threshold and flash behavior. In Orbit, an active shift indication temporarily overrides the warning-band colors, as it previously overrode the base color.
- Existing public2.1 `display-profile-v21` files remain readable, inheriting warning defaults without losing base color or metric choices. A changed selection saves the complete profile atomically with a `warnings=a,b,c` extension. Partial, invalid or noncanonical profiles are rejected; last accepted settings remain in memory. An unchanged selection does not rewrite a valid file.
- Menus read the latest profile before changing one field. The worker uses its existing100ms preference refresh. No additional diagnostic requests, transport work or telemetry freshness changes are introduced.

## Focused offline validation

| Check | Result and scope |
| --- | --- |
| Warning rendering |117 color/band/layout combinations produce distinguishable frames; each band's changed pixels remain separate, confined to the tach. Default full/dim colors and invalid-color fallback pass. |
| Existing shift behavior | Separate lamp/bracket pixels unchanged by warning choices; Orbit's active shift override and flash remain intact. |
| Tach maximum | All61 shift thresholds preserve full frames with the light disabled across10 RPM values and3 layouts (1,830 comparisons); maximum endpoints, alternate maximum, overrun clamp and invalid/hidden controls pass. |
| Menu and persistence | Actual menu source exercised with disclosed host framework boundary:39 warning choices,50 metric choices,13 base colors, focus/finalize rejection, atomic-write failure, plugin recreation and preference-reader recreation pass. |
| Menu-to-renderer settings | Production preference reader respects its100ms refresh and carries selections into all3 renderers; existing color/metric values survive warning changes. Host framework boundary, not a paired physical or receiver screenshot test. |
| Profile migration | Earlier canonical profile inherits defaults; partial/out-of-range/noncanonical extensions are refused without replacing the last accepted profile. |
| Regression | Existing150 metric/slot/layout choices, source freshness checks and legacy V23 layout/preference tests pass. Generated XML matches checked-in files, IDs are unique within their tables and across action/model tables, and all text references resolve. |
| Target artifacts | QNX6.5 ARMv7LE GCC4.4.2 worker and separate menu compiled. Worker dependency/import gate and menu43-word vtable/import gate pass; no unresolved strong imports. Compilation is not target worker execution. |

The corrected native HMI run selected all39 warning color choices through the ordinary Media/Radio entry and controller input. All three pages opened, each saved value was read back into the native menu, and Back/reopen retained all three final choices. No plugin callbacks were forced and no preference bytes were seeded. Page reopen is distinct from process restart, which was exercised only by the host test. The existing graphics/controller/platform accommodations and factory-background artifacts remain disclosed. The QNX worker itself was not executed and no paired receiver run or vehicle test was performed in this turn. Exact identities and results are in the [evidence summary](evidence/tach-warning-colors-20261208.json).

![Actual native warning-color page](images/public21/warning-menu.png)

![Actual native third-band choices after the binding correction](images/public21/warning-color-choices.png)

The first native run exposed a real XML binding defect that the initial host schema test missed: warning-page action212 duplicated the existing dashboard-style text model212. Bands1 and2 were selectable, but Band3 would not open. An additional settled controller press reproduced the failure. The corrected XML allocates actions220–222; a new cross-table uniqueness assertion fails on the original XML and passes on the correction. The failed native run, original package, screenshot, scene output and failing regression are retained privately. State-focus event IDs remain a separate namespace. No validation or callback guard was bypassed.

![Default warning bands, enlarged host-renderer preview](images/public21/warning-layouts.png)

This image shows the actual230×36 renderer output enlarged for inspection: simulated7,000 RPM, shift light disabled, unavailable diagnostic readings. It is not a windshield or receiver-emulator screenshot.

## Deployment boundary

Installed2.0.1, its saved settings and permanent startup, immutable release assets, original firmware and V4 remain unchanged. The candidate includes the preceding diagnostic recovery and tach-scale corrections. It still needs the public2.1 release gates and an authorized upgrade; this work does not establish that physical boost/gear dropouts are resolved. No new car session is requested by this change.

## Saved recovery

Engineering commit `dcecc3343b7ae6598130c890a52d037a28b17e34` is pushed on `v2-ux`. The private archive includes source, the incremental Git bundle, host tests, target artifacts, both native runs, failed controls and screenshots. A complete downloaded readback verified the archive SHA-256 and all1,208 manifest members; sharing is owner-only. [Sanitized recovery record](evidence/tach-warning-colors-recovery-20261208.json). Installed2.0.1 and V4 remain unchanged.
