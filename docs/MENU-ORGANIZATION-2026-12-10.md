# View-specific settings and Ramp gear — 10 December 2026

This offline change builds on the diagnostic recovery correction at `18ddd4c6e9e3ac611c3e3e03bdb4312c2e489f85`. The installed internal2.4.4-minimal candidate, settings, permanent startup, original inputs and separate V4 work remain unchanged. Public2.1.1 remains the release. This is not an install package.

## Menu organization

My Vehicle → Performance HUD now has four entries: Performance HUD On/Off, View, Shift light, and View settings. Shift light groups enable, flash and the existing RPM slider. The two toggles now require focus on that page; dashboard visibility still requires focus on the root page. The RPM slider retains its own page/focus guard.

View settings contains six explicitly scoped pages. Opening one configures that view; it does not select it. Select the active view through View. These are static native pages with explicit scope, not a claim of dynamically hiding inactive views.

| Settings page | Controls and scope |
| --- | --- |
| Wave / Converge / Orbit | Five shared data-field selections; shared tach and warning colors |
| Ramp | Shared tach and warning colors; dedicated gear remains fixed |
| Shift cue | Minimal brightness and cue color; square only |
| Shift cue + Ramp | Minimal brightness, cue color, shared tach and warning colors; dedicated gear |
| Speed only (MPH) | Minimal brightness and speed digit color |
| Speed alert (MPH) | Minimal brightness, speed digit color, alert color, threshold, cadence and pulse count |

The former Minimal view settings page was not global. Brightness applies to all four minimal modes only. Cue color is shared by the two cue modes. Speed digit color is shared by the two speed modes. Alert color/threshold/cadence/pulses affect only Speed alert. The new pages state those shared effects rather than pretending each copy is an independent preference. Existing shift enable/RPM/flash settings affect the six shift-capable views; speed views are unaffected. Tach colors remain shared by all five tach views.

Preference formats, paths, defaults and style numbers1–8 are unchanged. Browsing does not create preferences, reset data fields or change the current view. There is no migration or startup change.

## Shift cue + Ramp gear

Style6 now requests the verified manual gear through the existing selected-metric scheduler. It does not create another diagnostic client or poll the hidden five-field profile. Style5 remains RPM-only. Switching back to the full dashboards preserves their saved fields.

The minimal Ramp keeps the entire existing Ramp gear/bar geometry, including the gear at the left, with the denser cached bar-edge coverage already used by the minimal renderer. It no longer crops away the gear and shifts the bars left. The detached10×10 cue remains centered at y3 with a black gap; its existing enable, threshold, color and flash semantics remain intact. N/R/1–6 use the existing validated artwork. Stale, future-dated, unvalidated or out-of-range gear uses Ramp's existing unavailable dash. Stale RPM and factory withdrawal still suppress the complete optional view.

## Validation and artifacts

Optimized and address/undefined-behavior renderer checks pass, including eight distinct gear glyphs, exact equality to Ramp's gear pixels, invalid/stale inputs, unchanged full dashboards, detached cue separation and unchanged tach scaling. Callback tests pass all eight styles/seven minimal settings, moved-page ownership, wrong-owner/focus rejection, bounds, failed atomic writes, application recreation and worker preference reading. Four earlier settings implementations pass. Three descriptor reachability/scope tests and four preference-bridge tests pass.

QNX6.5 ARM worker and production/rehearsal menus compile in the retained isolated SDK. The production menu and worker pass static target ABI/import checks against retained runtime libraries. The unchanged diagnostic-recovery supervisor is `12249170fc4dee37683d01040fccb6ea4011fdf5df4e5e71354ca594b9d8849c`. New worker: `757be76a0e3806a83a0627e2fb9c36391ef2e1d4ab6bb533bd2d0fd40a19d9a0`. Production menu library: `fecc51805e22c4e63b4977ca2439115ecec823371d546f0357f22ff8ab7d4d99`. Static auditing is not target worker execution.

The new native HMI checks use `tools/organized_menu_smoke.py` with the existing isolated graphics/input/platform accommodations. The first attempt stalled on the factory Home page before reaching Performance HUD: later rotary inputs did not reach the native controller, and UIScene timed out. That failed control and the exact source/build inputs are retained privately. The second run exercised all eight selections and relocated shift controls, then caught two real descriptor issues: long scope notes clipped, and speed-settings states64/65 did not enter. The corrected descriptor uses unused states51–56, keeps all page IDs below64, shortens notes and moves the shared-brightness explanation onto its own settings page. No claim of a universal framework limit is inferred from this finite observation. The final production library registers matching focus handlers. Native test completion is recorded in the accompanying evidence; host callback tests are not substituted for it.

Private evidence: `outputs/menu-organization-20261210`, including build commands, source hashes, audits, original native runs/input events, failed controls and renderer output. No firmware, licensed libraries or vehicle originals are committed. A new matched correction transaction against the current installed baseline and physical acceptance are still required before installation. Do not reuse the historical2.1.1-baseline kit for this build.

The final production native run passed all eight view selections, all six scoped settings pages, the relocated shift controls and6700RPM slider,85% brightness, Red cue color,72MPH speed threshold, shared-setting readback through the other cue page, and Back/reopen with Shift cue + Ramp retained. The64/65 pages are replaced with51–56; shorter scope text is visible. Native application restart was not repeated: host callback recreation and the unchanged preference contract remain separate evidence. A subsequent intermediate boot failed root extraction before HMI; the identical final package succeeded on the retained retry.

[Sanitized verification](evidence/menu-organization-20261210.json) · [Actual native screenshots and labeled renderer preview](design/organized-native/README.md).

The final run resumed after correcting a test assertion: static localized text is exposed as a native `$handle`, not a literal string. Its screenshots showed the intended note. The same emulator/package continued through ordinary Back/knob events after rechecking the eight-view/RPM prefix evidence. Dynamic saved values remained asserted; no production predicate or callback was bypassed. Native graphics artifacts include occasional partial text redraw as well as lower-edge noise; final screenshots are unedited. The experiment-owned emulator was closed through QMP and its process absence verified.

Implementation and native evidence are pushed in `95d0267` and `45b233075c0846e5ea38175d15996b356f229b2f`. Private recovery was uploaded with owner-only permissions, downloaded, and verified against the archive SHA-256 and every manifest member. The [sanitized recovery receipt](evidence/menu-organization-recovery-20261210.json) records the exact checkpoint and verification scope.
