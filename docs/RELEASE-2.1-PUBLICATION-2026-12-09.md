# Public 2.1.0 publication — 9 December 2026

[Release and downloads](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.0) · [Release notes](RELEASE-2.1.md) · [Install](INSTALL-2.1.md) · [Upgrade](UPGRADE-2.1.md)

Published public2.1.0 from `fc320165c67d451cf3a4aef2b89bb0c8addd5e2a`, tagged `v2.1.0`. It packages the exact installed internal2.4.1 worker (`bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`) and production2.1 menu. No receiver firmware or installed car files were changed during publication. The reference car needs no reinstall.

The owner confirmed cold start without ENET. This is an owner report, not a captured cold-start trace enumerating every additional metric. Road endurance and individual extra-field behavior during driving remain pending. These limits appear in the release notes.

## Published artifacts and validation

| Asset | SHA-256 |
| --- | --- |
| `Supra-HUD-2.1.0-Runtime.zip` | `3570a4b907bbbafbb43dc1f54c5ef4998cccc75b4edc82d9e0f17bb564762ad9` |
| `Supra-HUD-2.1.0-Upgrade-Tools.zip` | `5cba99f68edaa60d74806e56312eaf4f5373c239407da8810e05c2bebb6c2f33` |
| `SHA256SUMS.txt` | `38036b4a576fa4dd2abee5df8ae39cfb47b4eddaa3e6ceabb73d57d8f1605003` |

The focused transaction suite passed203 tests. Extracted upgrade tools prepared the exact private kit from outside the checkout. Packaging rejected changed source identities, an incorrect installed baseline and missing cold-start confirmation. Both ZIPs passed integrity/member-hash verification. Authenticated draft downloads and subsequent anonymous public downloads exactly matched local artifacts. See [preparation evidence](evidence/release21-preparation-20261209.json) and [anonymous publication checks](evidence/release21-publication-20261209.json).

## Withdrawal and preservation

Public2.0.0 and2.0.1 compiled releases were changed to drafts after preserving their original metadata and all five assets with verified checksums. Their unauthenticated release API endpoints and direct compiled-asset downloads return404. Their source tags remain: GitHub may still return a source-tag page with HTTP200, which does not make the withdrawn compiled artifacts available. The first verification incorrectly required tag-page404; that failed assumption and corrected checks are retained privately.

V1 remains published and unchanged. The default branch has current2.1.0 landing documentation, menu/layout screenshots and install/upgrade instructions, without merging unrelated engineering or V4 work. Release tags remain immutable.

Original rollback packages, private upgrade inputs, validation output and source recovery are retained through the existing private recovery workflow. The [verified private recovery receipt](evidence/release21-recovery-20261209.json) records the owner-only Drive archive and complete downloaded readback: all311 members matched their manifest hashes.
