# Supra Performance HUD 2.1.1

A configurable performance dashboard on the Supra's **factory windshield HUD**, with native iDrive menus. Choose the readings, layout and colors that matter to you. The app yields to navigation and the radio selector, then returns automatically.

**[Download 2.1.1](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.1)** · **[Install](docs/INSTALL-2.1.1.md)** · **[Upgrade](docs/UPGRADE-2.1.1.md)** · **[Release notes](docs/RELEASE-2.1.1.md)**

**2.1.1 packages the installed handoff recovery repair.** The owner reports two completed drives, with intermittent row/boost dropouts still under investigation. It retains cable-free metrics and the existing worker/menu. Original2.1.0 compiled downloads are withdrawn because a handoff fault could leave the row inhibited; earlier2.0.x downloads remain withdrawn.

Public **2.1.1 = internal2.4.1 + handoff-20261209**. This release packages the exact installed worker without rebuilding it. Reference vehicle: **2026 Toyota GR Supra 3.0 Premium six-speed manual**, NBTevo_T24081I / QNX 6.5 ARM32 little-endian. Other configurations require their own compatibility verification.

## Three layouts

| Wave | Converge | Orbit |
| --- | --- | --- |
| ![Wave](docs/design/v21/wave-default.png) | ![Converge](docs/design/v21/converge.png) | ![Orbit](docs/design/v21/orbit.png) |

The performance row uses the proven **230 × 36** area. These are actual receiver-emulator captures with simulated telemetry, not windshield photographs. Factory speed is outside the custom row. [Screenshot provenance](docs/SCREENSHOTS-2.1.md).

## Choose your readings

Each of five numeric positions can show any of these ten readings:

| Reading | Units |
| --- | --- |
| RPM | RPM |
| Boost | PSI |
| Horsepower | HP |
| Torque | lb-ft |
| Manual gear | N, R, 1–6 on the reference car |
| Oil temperature | °F |
| Coolant temperature | °F |
| System voltage | V |
| Road speed | MPH |
| Atmospheric pressure | kPa |

The tach and shift light continue to use RPM regardless of the numeric fields you select. Stale or unavailable readings are withheld rather than shown as current data. HP/torque come from the factory sport feed; they are not measured wheel output.

## Controls in iDrive

Open **Media/Radio → Performance HUD**. Settings save immediately and survive restart.

![Native Performance HUD settings](docs/design/v21/native-main.png)

| Control | Behavior |
| --- | --- |
| Performance dashboard | Row on/off |
| Data fields | Select the metric for each numeric position |
| Dashboard style | Wave, Converge or Orbit |
| Tach color | 13 choices |
| Tach warning colors | Independent colors for three high-RPM bands |
| Enable shift light | Disable the light independently |
| Flash shift light | Flash or steady |
| Shift light RPM | Rotary slider, 1,000–7,000 RPM in 100-RPM steps |

![Native metric selector](docs/design/v21/native-metrics.png)

Color choices: Cyan, White, Blue, Green, Amber, Violet, Red, Orange, Yellow, Pink, Magenta, Teal and Ice Blue. Tach fill ends at the 7,000 RPM scale maximum, independently of the shift-light threshold. That threshold controls an indicator, not the engine limit.

*Menu images are real captured head-unit runtime from the native tests, with visible emulator graphics artifacts. [Capture details](docs/SCREENSHOTS-2.1.md).*

## What changed

- Factory connection for boost, gear and added diagnostic metrics, with deadlines matched to measured car responses.
- Five configurable numeric fields, 13 colors and restored configurable tach warning bands.
- Independent fast RPM requests with a 10 ms minimum spacing and callback-driven rendering.
- Shared diagnostic ownership, bounded recovery/freshness, and multi-trip error retention.
- Permanent upgrades preserve settings and startup, with exact worker/menu rollback.

After installation, a bounded journal contained **110 valid pressure pairs and 110 gear replies** through the factory connection. A separate rendering snapshot measured **13 ms median / 25 ms maximum RPM receipt-to-selection ACK**. This is not engine-to-windshield latency or a guarantee against all spikes. [Installation evidence](docs/FACTORY-METRICS-INSTALLED-2026-12-09.md).

## Install or upgrade

| Starting point | Action |
| --- | --- |
| No HUD installed | [Fresh-install requirements](docs/INSTALL-2.1.1.md) |
| Original public2.1.0 | [Matched two-file repair](docs/UPGRADE-2.1.1.md) |
| Unreleased internal 2.4 candidate | Use its matched worker-only correction kit |
| Internal2.4.1 with repaired supervisor/handoff | Already2.1.1; no reinstall |
| Another version or unknown files | Prepare a matched private kit; do not bypass identity checks |

The [compiled runtime](https://github.com/bryanmishkin/supra-native-hud/releases/download/v2.1.1/Supra-HUD-2.1.1-Runtime.zip) includes application binaries, the production menu and checksums. It is **not a universal installer**. A verified private drawing profile, target runtime audit, original configuration and exact rollback remain required. Firmware, vehicle data, credentials and SDKs are excluded.

Use the [v2.1.1 source tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.1.1) and the package’s separate original worker and handoff source identities; no binaries were rebuilt for publication. Active engineering is on `v2-ux`; the default branch's documentation does not mean its historical source tree builds 2.1.1.

## Verification and scope

The exact worker passed physical QNX checks, permanent activation and one normal restart. The owner confirmed boost/gear operation and then a cold start without ENET. All five extra readings returned valid original car responses and passed corrected offline timing tests; individual field behavior during longer driving remains pending. Native-menu and paired-receiver tests cover selection, persistence, layouts and complete-display cleanup. [Current status](APP-STATUS.md).

Extended road reliability and elimination of every intermittent dropout are not yet established. The release uses the existing custom HUD area; it does not expose the full 408 × 132 surface or modify receiver firmware. V3 remains separate research.

## Documentation

[Documentation index](docs/INDEX.md) · [HUD development guide](docs/HUD-DEVELOPMENT-GUIDE.md) · [Agent instructions](AGENTS.md) · [Compatibility](COMPATIBILITY.md) · [Operations](docs/OPERATIONS.md)

Thanks to [ryseek](https://github.com/ryseek) for G30 PiP/native pixel-path research and [Sq00ky / nanaisu and the Supra Android Auto contributors](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto) for upstream work. Preserve [third-party notices](THIRD_PARTY_NOTICES.md) and bundled licenses. Original project files have no additional blanket license grant. V1 and private recovery history are retained.
