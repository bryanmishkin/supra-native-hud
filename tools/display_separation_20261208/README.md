# Display separation experiments

Offline-only tools for the normal B006 RoadInfo bitmap path. The loopback client operates an already booted emulator; the separate orchestration scripts prepare isolated runtimes and own emulator startup and shutdown. The source-backed factory-coding experiment changes a verified coding-data byte only in a new runtime copy. These tools do not connect to a car, alter production application behavior, or add a display selector to the installed app. Original prepared inputs remain unchanged.

## Recorded evidence

The initial six-case experiment uses actual source-rendered 230 × 36 and 150 × 36 performance graphics, plus two 231 × 36 geometry derivatives. The derivatives append one opaque black column to the current 230-pixel graphic. The production C++ encoder and width guards remain unchanged; the experimental wider resource uses the existing Python RLE codec.

The first experiment completed 236 successful transactions and twelve phases. Both-display controls passed. Two 150-pixel graphics in one RoadInfo entry and a single 231-pixel graphic each appeared completely in the cluster while the entire HUD matched its factory baseline. The cluster had additional native navigation framing outside the source images, so the original strict selective-display criteria remained unpassed. Those observations are retained separately as source-placement evidence.

A fresh second experiment held one graph continuously through **230-pixel A → 231-pixel B → 230-pixel C**. Exact images appeared on both displays, then only the cluster, then both displays. In its middle phase, every HUD pixel matched the factory baseline and no cluster pixels outside the complete source image changed. All non-resource RoadInfo bytes were identical across the three selections. The two update phases contain only presence checks, resource upload, RoadInfo selection and retirement of the previous owned resource. There is no intervening graph withdrawal.

Both stock-configuration runs restored both complete displays exactly and retained their input-image hashes. These are receiver-emulator results with synthetic readings. The width-based result does not establish an explicit destination-selection API or vehicle behavior.

A third run used a separately verified, one-byte synthetic factory-coding variant in a fresh runtime copy. Its two unchanged 230 × 36 source images, wide-016 and wide-018, both passed the strict HUD-only goal: complete exact images on the HUD, every cluster pixel identical to the factory baseline, and zero HUD differences outside the source rectangle. Each phase retained fourteen exact observations over at least two seconds. All 33 transactions succeeded, owned resources were removed, and both complete displays returned to their baselines. The same source images had appeared on both displays in the second run's endpoints; the first phase's application request bodies were identical between runs. This demonstrates a factory configuration dependency in the emulator. App control, effects on other navigation content, vehicle behavior and a deployable product setting remain unqualified.

### Preserve the original classifications

The first run's strict classification requires complete source images on the target, an entirely unchanged non-target display, and zero target changes outside the source rectangles. Native cluster framing therefore makes its selective cases fail that strict goal even when custom content appears only in the cluster. Later ordinary both-display controls have that same framing. Do not replace the original false values.

The second run deliberately uses an observation goal, so its original top-level cluster_only_demonstrated flag remains false. Its three recorded phase classifications are both, cluster_only and both. The independent width-transition audit establishes that concrete sequence without changing the original result.

Cluster placement is state-dependent: the first run begins at y = 87 and later uses a native panel at y = 272. The second continuous sequence remains at y = 87. The client searches the complete outputs for exact source pixels instead of assuming one fixed cluster crop.

## Generate source fixtures

Requirements: Python 3, g++, AddressSanitizer, UndefinedBehaviorSanitizer, NumPy and Pillow. From this repository:

~~~sh
python tools/display_separation_20261208/prepare_frames.py \
  --output /absolute/path/to/new-routing-fixtures
~~~

Only on a host where LeakSanitizer cannot run, add --disable-leak-check. The recorded executor required that flag because of its ptrace environment; ASan and UBSan remained enabled. No leak-freedom result is claimed.

The portable wrapper compiles the same source generator and runs the same geometry-derivation step used for the recorded fixtures. It creates frames, logs and generation-receipt.json beneath the new directory. The [recorded generation receipt](recorded-generation-receipt.json) preserves the original source commit, compiler, flags, 66 frame identities and source hashes, with machine-specific source paths normalized. A separate execution of this wrapper reproduced all 66 BGRA/RLE pairs, all frame metadata, the CSV and the geometry receipt exactly. Its [parity receipt](fixture-wrapper-parity.json) records all 132 verified file hashes as a count, the original and reproduced receipt identities, matching source identities, successful exits and sanitizer log identities. This is fixture reproduction, separate from receiver execution.

The source generator obtains each Frame from the actual HudCore before passing it to the renderer and production RLE encoder. An initial draft directly constructed Frame and left the narrow renderer's segment flags uninitialized. That draft and its outputs are retained privately; no receiver experiment used them.

## Run the paired receiver client

Use the documented paired 008 emulator setup, exact private profile, retained prepared runtime images and verified same-host EGL factory references. The profile SHA-256 is pinned in the client. Run paired experiments serially. Establish full factory readiness before invoking this client; successful protocol replies are insufficient.

~~~sh
python tools/display_separation_20261208/separation_client.py \
  --repo /absolute/path/to/supra-native-hud \
  --hmiemu-root /absolute/path/to/pinned-HMIEmu \
  --runtime /absolute/path/to/booted-runtime \
  --profile /absolute/path/to/original-profile \
  --frames /absolute/path/to/new-routing-fixtures/frames \
  --plan tools/display_separation_20261208/plan.json \
  --reference /absolute/path/to/verified-same-host-reference \
  --output /absolute/path/to/new-matrix-results
~~~

The reference directory must contain hud.png and cluster.png. The client requires exact complete-display baseline matches, checks slots 8 and 9 before use, records requests and replies, waits for actual source-correlated pixels, and verifies withdrawal, resource absence and complete display restoration. The only network destination is the loopback port published by the local emulator.

The main plan contains:

| Case | Purpose |
| --- | --- |
| Current 230-pixel A/B | Both-display positive control |
| Current 150-pixel A/B | Narrow positive control |
| Two 150-pixel images, one entry | Reproduce the known structural separation candidate |
| Two 150-pixel images, two entries | Controlled grouping comparison; partial HUD content is not counted as a complete match |
| Single 231-pixel A/B | Test the native HUD width boundary |
| Current 230-pixel post-control | Confirm ordinary rendering and recovery after the experiments |

For the continuous width sequence, use a fresh receiver run and change the plan to width-transition-plan.json, with --stable-seconds 2. The unchanged client keeps the graph selected across its three phases. Do not modify a plan, input frame, client or reference while a run is active; the enclosing runner should snapshot their hashes before and after execution.

The separate hud-only-coding-plan.json uses the unchanged 230-pixel fixtures wide-016 and wide-018, with a strict HUD-only goal and the same full-display checks. It requires the separately verified, isolated synthetic factory-coding variant from its enclosing runner. This plan is not an application-controlled routing setting. Use --stable-seconds 2 and retain the original stock-configuration results for comparison.

## Independently audit saved files

~~~sh
python tools/display_separation_20261208/audit_saved_frames.py \
  --run /absolute/path/to/matrix-client-results \
  --frames /absolute/path/to/new-routing-fixtures/frames \
  --output /absolute/path/to/new-saved-frame-audit.json

python tools/display_separation_20261208/audit_width_transition.py \
  --run /absolute/path/to/transition-client-results \
  --frames /absolute/path/to/new-routing-fixtures/frames \
  --output /absolute/path/to/new-width-transition-audit.json

python tools/display_separation_20261208/audit_hud_coding_variant.py \
  --run /absolute/path/to/coding-variant-client-results \
  --stock-run /absolute/path/to/transition-client-results \
  --frames /absolute/path/to/new-routing-fixtures/frames \
  --output /absolute/path/to/new-coding-variant-audit.json
~~~

The saved-file audit reopens captures and verifies source/capture hashes, every declared complete-image rectangle, entire non-target identity and outside-image differences. It does not claim exhaustive detection of unrecorded transient states.

The transition audit also reads the actual saved SOME/IP requests and successful responses. It verifies the three source identities, widths, reversible display placement, unchanged RoadInfo fields except resource ID, absence of graph withdrawal between update phases, and exact full-display cleanup. It retains the original observation-goal metadata.

The coding-variant audit compares both unchanged source images against their stock both-display controls. It verifies exact whole-cluster preservation, no HUD changes outside the complete source image, identical factory baselines, unchanged application/profile/codec identities, identical initial request bodies, no graph withdrawal between updates, and full cleanup. Attribution to factory coding additionally requires the enclosing native proof, bounded input change and receiver-health receipts.

All output directories and audit files must be new. Original firmware, profiles, packet captures and complete receiver screenshots remain private. The committed tools, plans and normalized source identities contain no private input bytes.
