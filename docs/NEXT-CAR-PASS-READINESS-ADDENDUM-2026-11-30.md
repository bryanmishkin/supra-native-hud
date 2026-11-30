> New separate parked candidate: [three-row native performance text](HUD-NATIVE-TEXT-CAR-TEST-2026-11-30.md), with full008 emulator display evidence, exact protocol cleanup and explicit on-car visual-clearance/V1 restoration gates. This does not release the V2 persistent build or admit image/video experiments.

# Next Supra car pass — current readiness

Date: 30 November 2026

The parked baseline and explicitly authorized factory TestBmp pattern batch have now been completed. See [the sanitized session results](PARKED-CAR-RESULTS-2026-11-30.md); private packet captures, photographs, machine readbacks, and hashes remain in the local session archive. Do not repeat the completed A102 RGB, grid, or measurement cases. The next parked read-only sequence is in the [session worksheet](NEXT-CAR-PASS-WORKSHEET-2026-11-30.md).

## Verified current-pass outcomes

- Live Mac/HU network configuration and pinned HU/receiver firmware identity were captured. Do not carry these values forward as the configuration for a future session.
- V1 passed 15/15 installed-file checks before and after the pattern batch. The owner restarted iDrive; return verification passed hashes, worker health, heartbeat, and advancing RPM/frame data. V1 was left running.
- Ordinary D031 read returned `62 D0 31 FF 00`; semantics of `FF 00` remain unknown.
- Standard parked DME replies confirmed ordinary availability of RPM, coolant, road speed, oil temperature, module voltage, and barometric pressure for one stationary sample.
- Three fixed factory A102 patterns rendered on the windshield and received cleanup acknowledgements. The owner observed disappearance and normal displays afterward.
- The QNX loader was recovered privately and read twice byte-identically: 490,310 bytes, SHA-256 `7d1199d75bd1187dc3e1842fa89320e9eb82d7215ccf4ce251edcf033cf46baf`, ARM ELF32 EABI5. This closes the missing-file gap only; it does not prove either V2 candidate loads or runs on this car.

## Before another vehicle session

1. Continue static revision-008 firmware analysis of custom package/provider registration, caller ownership, upload transport, factory warning state, and resource-only removal. The separate Receiver004 emulator result is a lead, not proof for installed revision 008.
2. Re-run the target audit with the recovered loader included. Resolve the exact dynamic-loader and runtime ABI questions for the selected candidate without executing it on the vehicle.
3. Resolve warning arbitration and withdrawal when a custom graphic is already visible. Preserve the compile-time deployment deny until ownership and cleanup are independently established.
4. Prepare a compact read-only session to correlate actual selected manual gear against separately recorded recommended gear across labeled stationary states. D031’s `FF 00` response is not yet a gear decoder.
5. Record HUD mode, brightness, height, rotation, and projection boundaries; observe factory navigation, radio, speed, and warnings without placing experimental graphics over them.

## Vehicle gate

No custom drawing, V2 execution, or controlled driving is admitted by this document. A future custom parked trial requires all of the following first: exact current vehicle identity; preserved, healthy V1 and rollback evidence; candidate-specific target/runtime audit; independently verified custom resource ownership; warning-safe, acknowledged custom-resource removal and recovery; bounded display geometry; and explicit authorization for that exact test. Do not stop factory controllers, alter vehicle firmware, disable warnings, or use the fixed factory TestBmp pattern as a substitute for custom-upload proof.

The 30 November factory pattern result proves larger-area fixed factory rendering on this installed vehicle. It does not prove calibrated 408×132 physical coverage, arbitrary pixel access, an independently owned full-width HUD canvas, dynamic layer priority, or warning coexistence while drawing.
