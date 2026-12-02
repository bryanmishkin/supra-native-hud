# External binding follow-through — 2 December 2026

The requested replacement for the debugger-directed full-area sequence remains unproved. A real result must accept content and select/update the full408×132 surface through stock external messages, with no debugger calls, memory writes, substituted assets or receiver changes. An external service wrapping the successful debugger harness would not satisfy that requirement.

## Candidate and native execution

Earlier resource admission work found that both ListApplication and GuidanceApplication accept type7, but did not demonstrate its payload consumption. The normal B00E create response advertises114 generic resources at base0x07000000. This experiment examines that remaining distinction rather than repeating bitmap admission as proof of binding.

`external-generic-binding/native_generic.py` runs the exact008 converter at0x2bc4a6 with type7. It executes27 instructions, makes no intercepted calls, writes only the resource identity and type into the synthetic output structure, leaves the remaining56 sentinel bytes unchanged, and returns success. The type7 branch goes directly to the common return after metadata initialization. It never reads the source payload argument or enters a bitmap/package decoder. This is a native converter result with a synthetic output structure, not external admission or rendering proof.

## Paired external comparison

The external runner uses fresh copies of all original emulator images, loopback B00E and the existing factory TestBmp controls. Debugger and patch options are removed from the child environment. It compares bitmap type1 and generic type7 with the same original performance-artwork bytes. The four candidate IDs are checked absent before testing. Active list focus is republished unchanged; there is no focus withdrawal or STOP within the comparison sequence. The second half also activates the unchanged factory TestBmp5c node.

The initial attempt rendered the two ordinary bitmap controls, then the sender's success-only response assertion stopped on the type7 upload response. It restored both complete displays exactly and retained all eight image hashes. It did not preserve the unexpected response bytes and therefore does not establish that response's code or meaning. Its cleanup attempted removal of an ID whose upload had not succeeded, producing another assertion. This is preserved as failed harness evidence, not a successful binding test.

The corrected runner records every matched response before evaluating it, accepts a non-success response only for the specific type7 upload comparison, checks presence against actual upload success, and removes only successfully uploaded IDs. It retains the first attempt rather than overwriting it. Final visual results and preservation checks are recorded in the accompanying analysis JSON.

## Completed result

The corrected paired run completed eight comparisons and70 matched external transactions. All four normal bitmap uploads succeeded. All four type7/tag2 uploads returned SOME/IP error message0x81, return code0x24, with empty bodies; their IDs remained absent. This report does not assign an unverified semantic name to0x24.

The ordinary A/B list controls differed by20 pixels; the generic A/B captures differed by zero. With TestBmp active, all four complete408×132 crops remained pixel-identical to the factory grid and differed from the custom sources by28,019 or28,080 pixels. Thus neither successful bitmap uploads nor generic-resource selection supplied the full-area artwork.

Final HUD and cluster cleanup each differ from baseline by zero pixels. All eight original and isolated image hashes match; errors are empty and the emulator runner exits zero. The native converter result and actual external rejection are separate findings, not contradictory claims about the same admission stage. The external binding remains unproved, so no new full-area car test or installation is qualified.

Private evidence: `outputs/v3-external-generic-binding-2026-12-02` (initial attempt/native converter) and `outputs/v3-external-generic-binding-retry-2026-12-02` (completed comparison). No debugger was connected in either paired run.

## Reproduction and interpretation

Sources: `tools/emulator_picture_selection_008/external-generic-binding/`. Prepare a fresh `EXPERIMENT/work/supra-mid` copy of the original image directory, excluding `out` and `run`, then run from the workspace root:

```sh
TESTBMP_SETTLE_SECONDS=95 caffeinate -i work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/external-generic-binding/run.py --workspace . --experiment EXPERIMENT
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/external-generic-binding/analyze.py --experiment EXPERIMENT --original outputs/hud-full-emulator-008/supra-mid --manifest outputs/v3-testbmp-runtime-h-2026-12-02/asset-substitution.json
```

A rejected type7/tag2 combination does not prove that every type7 union representation is rejected. The independent native trace establishes that the observed type7 conversion branch does not consume custom artwork. Neither result proves all other external interfaces impossible. The earlier32-frame debugger-directed rendering proof remains valid within its stated scope; these external tests do not turn it into a deployable receiver interface.

V1 and V2 source, installed applications, startup configuration and physical receiver are untouched. No vehicle connection is made. No firmware bytes, captures or generated proprietary assets belong in the Git commit.

## Saved checkpoint

Source/proof commit: `dff9b4e`. [Private Drive evidence](https://drive.google.com/file/d/1wiUnnkx0ZeDTAYZ7O02xCEH3Vv_3f1bL/view):1,407,864 bytes, SHA256 `49db700bb16c11a506004727aa720b038f38010a9fd5ddeabf262a77699b6fca`. All250 archived file hashes were verified locally; Drive metadata confirms exact size and owner-only permissions. The archive contains the source at that commit, both attempts and native trace, without firmware images. This receipt was added afterward.
