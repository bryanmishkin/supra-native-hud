# Track B: stock consumer composition

The strongest new combination worth a bounded visual check is simultaneous B006 custom Guidance and B00E Popup content. Earlier stock-no-debug tests deliberately ran factory and Guidance phases separately; they did not measure this cross-service coexistence. This experiment does not repeat size ladders, generic uploads, TestBmp selector permutations or video metadata permutations.

## Prior constraints carried forward

- Native/live `NaviComingRoadHud` geometry is230×36 for both inspected modes. Aggregated dimensions narrow to bytes; native row-width and row-height checks still apply. Multiple road icons share this row, not independent vertically placed consumers.
- Popup/RadioTune geometry is272×132 at(172,54)..(444,186). Serialized icon nodes are28×28; content columns1/2/3 use text while0/4 copy bitmap. Previous tests already exercised full-size resource uploads and complete table selection; those are not new leads.
- TestBmp's proven rectangle is(36,54)..(444,186),408×132. Neither right-side consumer's geometry exposes the missing left136pixels.
- Lane/high-intersection geometry and fixed warning consumers have prior distinct constraints in the acceptance report. Internal vector constructors are not external shape admission.
- The separate V4 work now has genuine external460×237 video on the cluster. It leaves HUD unchanged; its1280×480 background proof is a different replay stage. Neither supplies evidence to repeat eliminated HUD destination/configuration permutations.

## New controlled test

Sources are in `tools/v3_track_b/`. Fresh copied emulator images, normal ignition messages, existing B006/B00E transport and independent cleanup are used. No debugger, receiver-memory modification, asset substitution, injected code or physical-car connection occurs.

1. Establish one230×36 custom Guidance frame; keep its graph and resources retained.
2. Run two externally supplied Popup text frames while Guidance remains active.
3. Withdraw Popup, capture whether the existing Guidance image resumes.
4. Withdraw Guidance and verify resource absence.
5. Repeat the identical two Popup frames alone, enabling pixel-exact comparison against simultaneous operation.
6. Withdraw Popup and compare both complete displays to baseline; verify eight image hashes.

The original historical runner checked processor launch commands before sending ignition. Current HMIEmu delays processor launch until CAN wake; the two initial attempts stopped at that host assertion before any application or diagnostic commands. Their failure evidence is retained under `v3-track-b-2026-12-02` and `v3-track-b-retry-2026-12-02`. The corrected runner starts its ordinary ignition feed before observing both processor command lines. This is a test-runner ordering fix, not receiver state manipulation.

Result evidence is retained in `outputs/v3-track-b-composition-2026-12-02`. See its `analysis.json` and captured frames for completed assertions.

## Verified result

The paired run exits zero. The Guidance control matches all230×36 source pixels exactly. For both distinct Popup text frames, the complete simultaneous HUD screenshot is pixel-identical to the corresponding Popup-only screenshot. Both have changed bounds(172,54)..(444,186), including factory frame decoration; these bounds must not be called arbitrary custom raster coverage. Popup hides the Guidance image rather than adding its region. With Popup withdrawn, the retained Guidance screenshot returns pixel-identically **without a Guidance re-upload or graph rebuild**.

Both complete displays return pixel-identically to their own baselines. Owned-resource absence checks and both client cleanup reports pass; all eight copied image hashes remain unchanged. Process launch records show both emulated processors running without debugger or paused-start flags.

This rejects this concrete composition as equivalent408×132 content. It also establishes a useful positive lifecycle result: native Popup priority and automatic return of retained Guidance work in this isolated receiver sequence. It does not prove warning priority for all alerts, head-unit supervisor recovery, or live-car behavior. It does not eliminate every possible stock consumer. No new video/scene candidate with independent evidence was established after reviewing the existing video, lane, high-intersection, list, radio and named-consumer findings; therefore no previously eliminated permutation was repeated.

Reproduce with the analysis Python environment: run `tools/v3_track_b/prepare.py --workspace WORKSPACE --experiment NEW_DIRECTORY`, then `run.py` with the same arguments, then `analyze.py NEW_DIRECTORY`. The scripts target emulator loopback only.
