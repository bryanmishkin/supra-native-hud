# Next car pass: current readiness addendum

Date: 30 November 2026

Pair this addendum with `Supra-HUD-One-Trip-2026-11-30.zip`. The original archive remains unchanged. It contains the V1 capture/pause/return workflow and a conditional 408×132 factory TestBmp RGB/grid/measurement sequence. Those cases investigate the factory diagnostic surface; they are not the V2 custom bitmap build or a proof of arbitrary pixel ownership.

## Current starting state

- The Mac is not connected to the car. Wi-Fi is `10.0.0.37`; all Ethernet interfaces were inactive at the last check. Historical vehicle IP addresses are not current configuration.
- V1 presence, running state, installed hashes, and rollback readiness must be read again at the car. Do not assume the historical state.
- The 64- and 68-pixel QNX audit-only candidates compile, but the exact QNX loader was not found in the local artifacts. No candidate has target runtime validation or approval for installation.
- D031 is a pending read-only probe. The archived explicit probe arrays contain no D031 reply, positive or negative. Selected manual gear and recommended gear remain uncorrelated.
- Independent custom-resource ownership, warning-safe arbitration/removal, and an independently bound larger windshield surface are not established. A visible custom tile could remain after cleanup becomes uncertain.

## Required order at the car

1. Connect the Mac to the parked Supra. Re-read the Ethernet interface, IP addresses, route, head-unit identity/firmware, and SSH availability. Save the live values; do not reuse the historical tuple.
2. Run only the kit's read-only pre-capture first. Record V1 status, all installed file hashes, factory warning/overlay state, HUD/display mode, and brightness. Keep V1 and rollback material unchanged.
3. Capture the normal factory service/telemetry baseline. Any D031 attempt must use the existing supported read-only path; do not change diagnostic sessions or access protected functions. Record actual selected gear separately from recommended gear.
4. Stop on identity mismatch, active/uncertain factory warning state, missing V1 preservation evidence, an abnormal factory display, or ambiguous cleanup. Save the evidence and restore/verify V1 through its documented cooperative procedure.
5. Do not install or execute either V2 audit-only candidate. Do not run custom bitmap variants, factory TestBmp draw cases, or other display experiments during this baseline pass unless their exact parked test has passed its safety gates and is explicitly authorized. Never let a test obscure speed or factory warnings.

## Gates before any display experiment

- Verify target loader/runtime compatibility for the selected candidate.
- Establish independently owned resource IDs and a tested resource-only withdrawal path that remains safe during factory activity, including warnings.
- Prove factory-warning coexistence and visible removal/recovery without stopping factory controllers or sharing unverified graph state.
- Confirm the vehicle/HU configuration and current V1 rollback path.
- Then authorize one bounded parked test at a time. Require a visible clear-display check and protocol cleanup acknowledgement before proceeding; stop on uncertainty.

The original ZIP's tests are conditional preparation, not current authorization and not V2 acceptance. Controlled driving is outside this pass and remains gated on parked acceptance.
