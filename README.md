# Supra Performance HUD 2.2

A configurable performance display on the Supra's **factory windshield HUD**, with native iDrive menus. Public **2.2.0** packages the exact installed **internal 2.4.6-rpm-display** build: eight layouts, organized My Vehicle settings, and the latest recovery fixes. No receiver firmware flash is required.

**[Download 2.2](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.2.0)** · **[Release notes](docs/RELEASE-2.2.md)** · **[Install](docs/INSTALL-2.2.md)** · **[Upgrade](docs/UPGRADE-2.2.md)**

The reference installation passed target checks and one normal restart with settings and permanent startup preserved. Longer road testing of this exact build remains pending; this is not a claim that every dropout has been eliminated.


**Prepared next build:** [Horizontal bar + gear](docs/HORIZONTAL-BAR-RELEASE-2026-12-11.md) is available in the private 2.3.0 candidate package on top of the current stability fixes, with exact 2.2.0 rollback. It adds a ninth view; it has not been installed or publicly released.

## Eight views

| View | Content |
| --- | --- |
| Wave, Converge, Orbit | Tach, shift light and five selectable numeric readings |
| Ramp | Rising tach with a large fixed gear indicator and shift light |
| Shift cue | One standalone square, normally hidden below the shift threshold |
| Shift cue + Ramp | Detached square above the smoothed Ramp tach, with gear |
| Speed only | Large MPH digits |
| Speed alert | MPH digits with an optional threshold-triggered color pulse |

| Wave | Converge | Orbit |
| --- | --- | --- |
| ![Wave receiver capture](docs/design/v21/wave-default.png) | ![Converge receiver capture](docs/design/v21/converge.png) | ![Orbit receiver capture](docs/design/v21/orbit.png) |

These are actual receiver-emulator captures with simulated telemetry. All views use the established **230 × 36** custom area, not the full 408 × 132 projection. Factory speed remains separate.

![Shift cue + Ramp with gear](docs/design/organized-native/ramp-gear-preview.png)

*Shift cue + Ramp above is an enlarged output of the production renderer with simulated RPM/gear, not a windshield photograph or receiver screenshot.* [More captures and provenance](docs/SCREENSHOTS-2.2.md).

## Controls in My Vehicle

Open **My Vehicle → Performance HUD**. The root has four entries: **Performance HUD On/Off**, **View**, **Shift light**, and **View settings**.

![Actual native Performance HUD menu](docs/design/organized-native/main.png)

Settings pages explicitly identify which views they affect. Opening a settings page does not switch the view; choose it through **View**. Your full-dashboard field choices remain saved when using a minimal layout.

- **Shift light:** enable/off, steady/flash, and a rotary 1,000–7,000 RPM slider in 100-RPM steps. Applies to the six shift-capable views, not the two speed views.
- **Tach and warning colors:** shared by the tach views, with 13 color choices. Tach fill still ends at 7,000 RPM independently of the shift threshold.
- **Minimal brightness:** 25–100%, shared only by the four minimal views. Cue color affects the two cue views; speed digit color affects the two speed views.
- **Speed alert:** enabled only by selecting that view. Separate 20–150 MPH threshold, 3 MPH hysteresis, 0.5/1 Hz cadence and 1–3 pulses. It changes digit color rather than blanking the speed. This is distinct from the RPM-based shift cue.

Menu images are actual native head-unit emulator output; visible graphics artifacts are retained. Physical My Vehicle entry and saved settings were also verified separately on the reference car. [Controls and scope](docs/SCREENSHOTS-2.2.md).

## Choose your readings

Wave, Converge and Orbit each use five shared configurable numeric positions. Choose **RPM, Boost PSI, HP, Torque lb-ft, Manual gear N/R/1–6, Oil °F, Coolant °F, System voltage V, Road speed MPH, or Atmospheric pressure kPa**. Ramp views have a fixed gear indicator; minimal views do not display the five-field profile.

The tach and shift cue always use RPM independently of the chosen numeric fields. HP/TQ come from the factory sport display feed, not measured wheel output. Stale or unavailable data is withheld. Cable-free boost/gear operation was confirmed on the reference car in the retained factory-route build; this release preserves that route. Each added metric returned valid original vehicle responses, but individual extra-field behavior over extended driving is not fully qualified.

Color choices: Cyan, White, Blue, Green, Amber, Violet, Red, Orange, Yellow, Pink, Magenta, Teal and Ice Blue.

## Stability and response

2.2 fixes rejection of an already-fresh RPM cache, improves recovery from missing telemetry replies, and allows a narrowly qualified late display response to drain before clean withdrawal and a new worker. It adds more useful fault timing and receive-progress records while retaining factory priority, freshness checks and the earlier handoff repair.

Fast RPM acquisition retains **10 ms minimum request spacing**, callback wakeups and immediate first-on flash behavior. The latest offline production-worker test covered 44 threshold crossings with a **20.501 ms maximum** modeled source-to-peer-selection delay and no missed crossings. This is **not measured engine-to-windshield latency**, nor a guarantee about fault recovery time. Shared optional native-send blocking remains a separate engineering limitation.

A permanently lost or invalid display reply can still leave ownership uncertain and the custom row inhibited. These cases are not relabeled as recovered. [Recovery tests and limits](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md).

## Install or upgrade

Reference: **2026 Toyota GR Supra 3.0 Premium six-speed manual, NBTevo_T24081I, QNX 6.5 ARM32 little-endian**. Other targets require their own compatibility verification.

The [runtime ZIP](https://github.com/bryanmishkin/supra-native-hud/releases/download/v2.2.0/Supra-HUD-2.2.0-Runtime.zip) contains application components, menus, checksums and source provenance. It is **not a universal installer**; a verified private drawing profile, matching original configuration/runtime and exact rollback are required. Firmware, profiles, raw logs, credentials and SDKs are excluded.

| Starting point | Next step |
| --- | --- |
| Exact internal 2.4.6-rpm-display already installed | Already public 2.2. No reinstall or rearm for the release label. |
| Exact internal 2.4.5 with organized My Vehicle menus | Qualified pair-only correction; preserve menus, all eight settings and permanent enable. |
| Public 2.1.1 or another older build | Matched combined worker/supervisor/menu upgrade, with a compatible rollback. Do not use the 2.4.5-only kit. |
| No HUD or unknown files | [Fresh-install requirements](docs/INSTALL-2.2.md) and [compatibility review](COMPATIBILITY.md). |

[Upgrade and recovery requirements](docs/UPGRADE-2.2.md). Public 2.1.1 remains historical; withdrawn 2.1.0/2.0.x binaries are not an installation prerequisite.

Use the [v2.2.0 source tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.2.0) and manifest's per-component compiled-source identities. No binary was rebuilt for publication. Active engineering is on `v2-ux`; `main` carries landing documentation, not a promise that its historical source builds this release.

## Documentation

[Documentation index](docs/INDEX.md) · [Screenshots](docs/SCREENSHOTS-2.2.md) · [Operation and logs](docs/OPERATIONS.md) · [Current status](APP-STATUS.md) · [Development guide](docs/HUD-DEVELOPMENT-GUIDE.md) · [Agent guide](AGENTS.md)

Thanks to [ryseek](https://github.com/ryseek) for G30 PiP/native pixel-path research and [Sq00ky / nanaisu and the Supra Android Auto contributors](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto) for upstream work. Preserve [third-party notices](THIRD_PARTY_NOTICES.md) and bundled licenses. Original project files have no additional blanket license grant. V1 and private recovery history remain preserved.
