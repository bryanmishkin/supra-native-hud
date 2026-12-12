# Dual-display development ledger — 12 December 2026

## Baseline and preservation
- Handoff read in full. Latest local and remote v2-ux: d629253413567299cd4ea94ad08f1aa5c4ff5d19.
- Isolated branch: feature/dual-display-20261212. Nine-layout 2.4.7-horizontal baseline; installed 2.2 remains unchanged.
- Other worktrees, unpublished tools/v22_settings_ux and V4 remain untouched. No vehicle access.
- Drive source folder is private. Downloaded separation evidence matches its published SHA-256.

## Feasibility evidence reused
- December 8: 231-pixel geometry reaches cluster only; HUD-only demonstration changed factory coding and is not a qualified app setting.
- December 11: stock graphics application simultaneously renders HUD bitmap and separate cluster PiP panel. The compact strip stays mirrored. Active model detachment is not reliable cleanup.
- Existing full withdrawal restores both complete displays. New experiment will test fresh cluster-only construction and controlled withdrawal/reconstruction transitions.
- No product mode or physical readiness claimed.

## Milestone 2 — actual receiver lifecycle
- lifecycle-01 refused/failed before receiver startup completed; no rendered result. Original failure retained.
- lifecycle-02 executed all transitions and exact cleanup, but captured a transient factory menu as its baseline. Rejected as an acceptance run.
- lifecycle-03 requires six consecutive complete-frame matches against the retained factory baseline before drawing. Fresh cluster-only content works; HUD is pixel-identical to factory baseline. Distinct simultaneous panel/HUD works. Seven full withdrawals restore both entire displays byte-for-byte as RGB.
- Source 460x237 input yields changed panel bounds [829,125,1243,344) (414x219). This is an emulator video input, not native Screen transport proof.
- Road-only native presentation repositions its mirrored strip and adds a native frame. Empty-cluster comparisons are therefore not the right independent panel-removal oracle. lifecycle-04 adds matched Mirror controls for exact comparison; previous failures retained.
- The source index60 in lifecycle-02/03 is the existing shift-settings preview, not tach telemetry. lifecycle-04 uses tach indices30/50.
- HUD-only with cluster Factory Only remains unsupported by the qualified application paths. Previous coding-modified demo is not an authorized solution.

## Milestone 3 — native cluster profile and dashboard components
- lifecycle-04 passed all complete-frame checks: fresh cluster-only, simultaneous displays, independent panel removal, and eight exact two-display restorations. Factory pixels outside the measured custom regions were unchanged in this fixed scenario.
- Native metadata type 8402 was the wrong profile for this receiver scene. The failed mixed-profile run remains preserved. A fresh type 4402 run, using the retained native metadata serializer, changed 9,141 cluster pixels for A→B; the corresponding convenience-encoded same B changed zero pixels. No receiver patches or debugger used.
- C++ Performance, Vehicle Health and Custom four-field dashboards use the existing ten metric definitions, provenance/freshness rules and unavailable values. Independent settings serialization defaults to Mirror and rejects malformed/untrusted files. No production worker/menu integration yet.
- Twenty source frames through native 4402 metadata, including repeated unchanged health frames, corresponded to changed/unchanged receiver panels. HUD input comparisons and exact full-display cleanup passed. Source-loss alone retains stale cluster pixels; explicit withdrawal remains required.
- Host video pacing median 211.52 ms, p95 226.23 ms. The 6,267 ms maximum includes intentional producer silence/withdrawal; this is not a continuous refresh bound or photon latency. Dashboard source changes were supplied once per second. Host renderer CPU averaged 0.014001 ms/frame in its component test, not target performance.
- Separate renderer and bounded Screen qualification probe compile for QNX ARM EABI5 using the retained licensed GCC 4.4.2 SDK. All strong import names resolve against retained libraries; version resolution and target execution are not asserted. Initial build/audit failures are retained.
- This is a development milestone, not an installation candidate. Continuous Screen ownership, factory handoff integration, native menu wiring and an upgrade/rollback transaction still require implementation and qualification. HUD-on/cluster-Factory-Only remains unsupported by the established road-image interface.
