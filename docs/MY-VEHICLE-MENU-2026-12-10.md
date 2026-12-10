# Performance HUD under My Vehicle — 10 December 2026

The prepared stabilized/minimal HUD candidate now opens at **My Vehicle → Performance HUD**. Native HMI controller entry, all four minimal choices, brightness and speed-threshold sliders, Back to the same selected My Vehicle row, and reopen with retained values passed. The installed public2.1.1 HUD and Media/Radio menu remain unchanged. This is an offline candidate, not a vehicle installation or public release.

## Exact change

The generated descriptor changes `applicationType` from `Custom` to `VehicleInformation`, retaining weight200, plugin identity and title. It removes the Media-specific `entryButtonFocusID`, `insertAfterFocusID` and `insertStateID` attributes. The complete actions/models/state tree is identical; the other four menu files, native library, stabilized worker and supervisor are byte-identical to the prior qualified candidate. All72 compiled-source identities were checked. No binary rebuild or receiver change was needed.

This reuses the native placement established in `tools/menu_placement/README.md` at b5b1234, now tested with the current expanded production package. It is a direct My Vehicle row below Driving information in the retained1440×540 BMW-skinned native bench. It does not establish nesting inside Displays → Head-up display or physical Toyota registration.

## New validation and reused evidence

The uninstrumented production menu was entered through ordinary Home and knob events. Modes5–8, brightness85%, speed threshold72MPH, Back and reopen retained the selected values. The test did not seed preferences or call settings callbacks directly. The native localized row is a text handle; its screenshot and actual settings consumer establish its label and behavior. Existing HMI graphics/input/platform accommodations and visible lower-edge rendering artifacts remain disclosed. The two failed harness controls and original raw runs are retained: the first expected a text literal; the second navigated before initial Home presentation settled. Neither required a production change.

The prior [combined native-menu/HUD evidence](MINIMAL-MODES-INTEGRATION-2026-12-10.md) is reused, not rerun or attributed to this relocated entry:21 stages,2083 full230×36 matches, native HMI and supervisor restart persistence, and exact complete-display cleanup. The unchanged menu library, child state tree, preference contract and HUD binaries justify that reuse. The same applies to the ten host recovery cases and sanitizer results. The original upstream missing-RPM-reply cause remains unresolved.

The refreshed package passed23 focused menu/bridge/transaction tests and82 actual-file interrupted upgrade/rollback cases. Fourteen original paths were guarded at every mutation, with retained owner preferences and permanent startup. Exact original Media/Radio menu restoration precedes matched HUD rollback; old handoff components are rejected. Process health, target library match and mount state in the transaction rehearsal are modeled boundaries. Target static ABI/import audits passed again during packaging; no target worker execution or physical restart was performed.

## Selected package and next session

`docs/NEXT-DEPLOYMENT.json` selects this new private package, internal2.4.4-minimal/public2.2.0-candidate. The prior Media-entry package remains historical. See `NEXT-MINIMAL-UPGRADE.md`: logs first, exact current baseline/loader checks, guarded combined upgrade preserving all settings and permanent enable, one normal owner restart, then brief My Vehicle entry and HUD acceptance. No additional long stability wait is introduced.

The remaining placement-specific check is the real Toyota My Vehicle entry and Back behavior on the next authorized session. No vehicle connection, deployment, startup change or firmware operation occurred here.

[Sanitized evidence](evidence/my-vehicle-menu-20261210.json) · [Actual native screenshots](design/my-vehicle-native/README.md).

Private original outputs, failed controls, manifests and refreshed kit are under `outputs/my-vehicle-menu-20261210`. Firmware, licensed inputs and rollback bytes remain outside Git.

Source engineering commit `62e30ae9b1112cc1e2262585ffbd866d34cce858` is pushed. The owner-only Drive backup was downloaded and all1,249 members plus the complete archive SHA-256 verified. See [recovery verification](evidence/my-vehicle-menu-recovery-20261210.json).
