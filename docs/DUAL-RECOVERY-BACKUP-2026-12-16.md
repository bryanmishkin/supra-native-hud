# Dual recovery private backup — 16 December 2026

The integrated runtime is committed at `4110ebf4020ec4d208b50e08bbf6bf33daf7fb49`.
Final tests, the failed repeated-startup decision and packaging changes are at
`d8172cbb38e2a21b2479241b4ebe0a5e56d45a85`, branch
`fix/dual-recovery-integration-20261216`. This receipt is a later documentation
checkpoint; it does not change or rebuild the archived runtime.

Both new archives were uploaded during this work, downloaded again, and checked
member-by-member against their manifests. The cumulative index preserves the
previous 35 checkpoints and now lists **37 archives / 38,568 members**. Its
downloaded bytes also match. Local originals remain intact. Drive permissions
were verified as private owner-only for the new archives.

| Artifact | Verified size | SHA-256 | Link |
|---|---:|---|---|
| M36 implementation checkpoint | 24,584,499 | `1e28efb624fe657895ace5c25c7879e3fbec7f379ecb426e0f43be7b5c43ccad` | [Private M36](https://drive.google.com/file/d/1rI6Rv1L_Wkq7Rtnww43EJ9j86QVKjgXg/view) |
| M37 final results and review package | 32,117,734 | `91ac1d9a4c1f32e40327fb56b9090dbddd2d069d29705059826d906a5123705a` | [Private M37](https://drive.google.com/file/d/1Kgr9SoT8Y1WJTGnH4OBf9Ridl81VI5jn/view) |
| Cumulative artifact index | 22,742,150 | `cdb9dd0972969c500578062e243817ccac7339bad6d07b05ab61d3ecd02bfd0d` | [Private index](https://drive.google.com/file/d/1AyGjdgTrItnFWBtegCmiBvpfFBWNR67p/view) |

M37 includes 2,011 manifest-listed entries, own QNX binaries and exact installed
application/menu rollback, source snapshot/patch, focused tests, native QNX
fixtures, actual receiver screenshots, successful/failed paired runs, build
receipts and the unapplied handoff. The source snapshot's 2,083 regular Git
entries were verified against their Git object identities. Original firmware,
profiles/configuration originals, SDK/runtime libraries, native disassembly and
credentials are excluded and remain in their retained local locations.

The package is **review-only**, `stationary_trial_ready=false` and
`installation_ready=false`. It contains no qualifying repeated-run receipt and
execution is explicitly refused. One 55-state paired run passed; two repeat
boots failed factory initialization before the custom app. That offline blocker
must be resolved before scheduling another dual-display car trial. The current
installed HUD, all settings, permanent startup, car and separate V4 work are
unchanged. The separately prepared battery observer is not replaced by this kit.

[Implementation and full scope](DUAL-RECOVERY-TRIAL-2026-12-16.md) ·
[Machine-readable backup receipt](evidence/dual-recovery-backup-20261216.json).
