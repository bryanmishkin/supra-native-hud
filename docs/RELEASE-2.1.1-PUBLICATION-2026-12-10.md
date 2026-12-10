# Publication of installed handoff repair as2.1.1

At the owner's request, public2.1.1 packages the exact installed internal2.4.1 worker/menu plus the9December handoff repair. It is the build the owner reports survived two drives. It is not the held Ramp candidate or the new, uninstalled10December stability correction.

[Latest release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.1) was published from engineering commit `45cdec08612fcfd66803d6ae4b3a7aaec3eecece`. The main landing-page update is `577dd350e3525a8243ef86014303dd9d31bd3703`.

- `Supra-HUD-2.1.1-Runtime.zip`:391,808bytes,22files, SHA-256 `8629e626813f9b7ab320cf086a487784c6c7c13630fb6db69f6bbbf82348aaec`.
- Packaging replaced exactly the supervisor and handoff library. All other runtime/menu bytes match the previous release. No binary was rebuilt for2.1.1.
- The compiled worker source is pinned separately to `fc320165c67d451cf3a4aef2b89bb0c8addd5e2a`; repaired components to `6dff68597c5e680c32a8006d20dd697cd2aa3688`. The package records their hashes.
- Draft and anonymous published asset readbacks matched both local release files. Tampered input and existing-output controls refused packaging.
- The2.1.0 release was moved to draft. Its unauthenticated release API and previous compiled asset URL returned404. The source tag, assets in the withdrawn draft and exact private rollback were preserved. Older2.0 compiled releases remain withdrawn; V1 is unchanged.
- New install/upgrade documentation preserves the matched baseline/permission/rollback requirements. This is not a universal installer for unknown cars. The reference car already has these exact repaired bytes and needs no reinstall for this release label.

The release notes explicitly retain the known intermittent row/boost dropout limitation. The owner report is not a claim of fault-free endurance. Installed files, settings and startup were not changed by publication.

[Release notes](RELEASE-2.1.1.md) · [Package verification](evidence/release-211-publication-20261210.json) · [Separate uninstalled fixes](STABILITY-FIXES-2026-12-10.md).

The release assets, withdrawn runtime and publication evidence are included in the [verified private recovery](evidence/stability-fixes-recovery-20261210.json).
