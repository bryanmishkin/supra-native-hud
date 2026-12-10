# Performance HUD menu placement

The target is a native **My Vehicle → Performance HUD** row on the reference Supra, NBTevo_T24081I, iDrive 6 on QNX 6.5. The comparisons below concern the center-screen menu. The Supra HUD renderer already consumes the settings independently.

## What to reuse

| Pattern | Source evidence | Application to Performance HUD |
| --- | --- | --- |
| A named app directly in My Vehicle | Eight descriptors in the [pinned iDriveDeck packages](https://github.com/inotbarnacle/iDriveDeck/tree/25bfa75ab5e21c4816ce2357f20718688b960175/packages) use VehicleInformation. All omit insertStateID, insertAfterFocusID and entryButtonFocusID. | Use the category on our existing descriptor. Keep our app name, connector, weight, actions and controls. |
| Native OPTIONS submenu | ShiftDeck declares an optionComponents button linked by hmiAction to its shift-light page. BoostDeck and MHD+ use the same approach for secondary controls. [Current ShiftDeck descriptor](https://github.com/inotbarnacle/iDriveDeck/blob/main/source/native/manifests/ShiftDeck.xml) | If we add a dashboard preview page, OPTIONS can open shift-light settings from that page. |
| Settings values and navigation have separate actions | ShiftDeck uses hmiAction for transitions and raAction for choices. HudTest binds its enable checkbox to a Boolean model. | Keep our existing checkbox, rotary RPM, save and cancel handling. Moving the launch row alone does not require rewriting the settings worker. |
| An explicit alternative parent | An Android Auto contributor reports inserting a ConnectedDrive row after focus 4475 in state 50. [Issue 55](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/issues/55) | Prepare Connected Services as a separate bench candidate. It uses the existing plug-in row mechanism. The CarLife home tile in the same issue is a different feature. |

In the eight pinned examples, the entry button also has property 23 set to 2. Its role in placement has not been established. Our first trial varies only the app declaration. The old HUD Gauges worker was archived. The maintainer records no further Supra HUD support in [issue 140](https://github.com/inotbarnacle/iDriveDeck/issues/140#issuecomment-7160904947).

## What other Supra owners observed

- An A90 owner on T23235J reports opening My Vehicle → Bootmod3 Suite after a parked reboot. [Issue 128](https://github.com/inotbarnacle/iDriveDeck/issues/128)
- A second A90 report on T23235J records BoostDeck and Engine Fault Codes opening after a parked restart. [Issue 37](https://github.com/inotbarnacle/iDriveDeck/issues/37)
- A 2024 Supra owner on T23235J reports six verified installations with no visible entries after reboot and sleep. A commenter suggested checking app coding. The thread does not confirm the cause. [Issue 250](https://github.com/inotbarnacle/iDriveDeck/issues/250)
- The maintainer added T24081I based on matching framework hashes and explicitly left on-car menu registration unverified in that release. [v0.7.5](https://github.com/inotbarnacle/iDriveDeck/releases/tag/installer-v0.7.5)

## Preparing an offline comparison

Run the following with a copy of the descriptor used in the bench fixture. Each command creates a new XML file and refuses to overwrite an existing file.

```sh
python3 tools/menu_placement/prepare.py SupraV22Settings.xml my-vehicle my-vehicle.xml
python3 tools/menu_placement/prepare.py SupraV22Settings.xml connected-services connected-services.xml
```

Keep the original descriptor as the comparison. Record the firmware, HMI skin and coding for each run. Enter from the home screen using the controller, capture the parent row and its label, press it, verify the controls, press Back, and capture the same parent. Startup autofocus in the rehearsal can open the settings page without exercising the launch row.

## Native HMI result, December 7

**My Vehicle passed in the native HMI emulator.** The firmware UI was the retained 1440 × 540 BMW-skinned bench fixture. The owner’s physical T24081I Toyota head unit was outside this test. The host used software rendering, and controller events reached the normal guest input bridge through its shared-memory queue.

Starting from Home after the rehearsal's startup focus request, the controller selected My Vehicle. The list contained Performance HUD below Driving information. Five clockwise turns highlighted the row. Pressing the controller opened the Performance HUD page with dashboard enable, shift-light enable, flash and RPM controls. Back returned to My Vehicle with the same entry selected. Reopening and pressing the dashboard checkbox produced the native toggle callback and saved the value off in the guest. The app registration was the only descriptor change. Neither setting the reference entry-button property 23 nor borrowing BoostDeck's connector or weight was necessary for this test.

[Highlighted row](evidence/vehicle-highlight.png) · [Opened settings](evidence/opened.png) · [Back destination](evidence/returned.png) · [Toggled control](evidence/toggled.png)

The connected-services descriptor has only been checked for XML structure and preservation of the action and state tree. The nested factory HUD settings parent is a separate target.

### Exact-firmware project reference

[SupraLink](https://github.com/kchan438/supralink) reports working on T24081I. Its [shipped XML](https://github.com/kchan438/supralink/blob/main/installer/payload/BoostDeck/BoostDeck.xml) uses VehicleInformation, weight 210 and an optional preview model. It occupies the BoostDeck slot. [Issue 25](https://github.com/kchan438/supralink/issues/25) distinguishes F32 emulator navigation from pending parked-car verification of its swipe and Back behavior. Our independent Performance HUD row used weight 200 and the existing SupraV22Settings plugin.

## Current candidate, December 10

The expanded stabilized/minimal-mode candidate now selects this My Vehicle registration. See [the current relocation report](../../docs/MY-VEHICLE-MENU-2026-12-10.md). The installed Media/Radio menu is unchanged; exact rollback retains it.
