# Minimal HUD modes — design handoff, 10 December 2026

**Owner clarification:** reuse **Ramp** wherever feasible and smooth jagged edges. The current established dashboard is **230×36**; the historical 150×36 wording below is retained as provenance, not current scope. Read the [implementation and limitations](../../MINIMAL-HUD-MODES-2026-12-10.md). Only links and this clarification were added to the supplied handoff. Original Markdown SHA-256: `d16669803230e7d795a3178513480508fb46473f2e39ce538052742d6eec5f2b`.

![Four minimal Supra HUD concepts](concept-original.png)

These are optional presentation modes for the eventual settings menu. They are visual concepts, not claims that each signal or composition is already available on a larger physical projection. Preserve the existing wave-tach artwork and proportions wherever the tach appears. The shift cue is a separate square, centered above the tach, with clear black separation.

| Mode | On-screen content | Behavior intent |
|---|---|---|
| **Shift cue** | One centered square only. | Normally dark/hidden; illuminates at the selected shift threshold. No tach, speed, labels, or extra graphics. |
| **Shift cue + wave tach** | Existing wave tach unchanged, with one detached square centered above it. | User’s preferred performance layout. Square is a single block, high contrast, and independent of the tach animation. |
| **Speed only** | Large speed digits only. | Minimal cruising mode. Digits remain steady during ordinary driving. |
| **Flashing speed** | Large speed digits with a brief amber/red flash state. | Optional alert presentation when a user-configured speed threshold is crossed. This is a concept only: no speed source, threshold behavior, or flashing policy is asserted by this mock. |

## Design constraints for implementation

- Let users choose a mode; do not make the sparse view the only default.
- Keep brightness, color, threshold, and flash timing configurable where supported.
- The shift square is a standalone element above the tach, never merged into or substituted for the tach wave.
- Use the same tach geometry and styling as the accepted wave-tach mock. This handoff does not authorize redesigning it.
- Speed-alert behavior must be opt-in, use a validated speed source, and avoid rapid flicker around the threshold (for example, use explicit hysteresis and a bounded flash cadence).
- Do not add decorative borders, labels, gradients, or secondary readouts to the in-car minimal modes. The borders and captions in the concept sheet are for presentation only.
- The mock shows relative layout only. It is not a measured HUD pixel map, projection-footprint proof, sunlight/contrast test, or polarized-eyewear test.

## Historical evidence boundary (superseded)

V2.2 already has offline-tested dashboard On/Off, shift-light enable, steady/flash mode, and adjustable shift RPM settings. The one-square-only and speed-only views still need implementation and signal/ownership review. The exact full-area surface remains unresolved; the established compact B006 road-image footprint is 150×36. The original handoff referenced the V2.2 candidate and projection-options review in the separate menu research workspace.
