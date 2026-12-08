# 2.0.1 release verification — 8 December 2026

The owner requested repackaging 2.0 with the measured performance improvement. The exact installed worker was published as patch **v2.0.1**, preserving the original v2.0.0 tag and release assets. Source/tag commit: `0473769b33c88efe36a4370cc1fc1d8f3d923c72`. No binary was rebuilt during packaging.

[Published release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.1) is the GitHub latest release. The default page and current guides were updated by documentation-only main commit `601998f74d492df75097729f0c512adb3b60e7e7`; main source and V4 were not merged or changed. The source tag is the release build reference.

| Asset | Bytes | SHA-256 |
| --- | ---: | --- |
| Supra-HUD-2.0.1-Runtime.zip | 353790 | `7dadb2ee83193c1c34514aad7c3208d47cb9dec64c40ad44c41cb9d4e4633b0f` |
| Supra-HUD-2.0.1-Upgrade-Tools.zip | 49091 | `ef572daf186dca574475a48931d7778312bf892aec1e34269f72afa01678e952` |

Both uploaded ZIPs and the checksum file were downloaded from GitHub. Whole-archive SHA-256, ZIP integrity and every internal checksum passed. Runtime contains eight application components and five menu files; comparison with all 13 original 2.0 payloads changes only `supra-standalone-parked-qnx`. The runtime has 21 total members, and the tools archive 25. All 68 captured worker-source input hashes match the release checkout.

Nine offline package controls passed: exact artifact/member readback, original-release payload comparison, public allowlist, refusal to overwrite output, escaped provenance refusal, changed-source refusal, changed-binary refusal, symlink refusal, and extracted-tools imports/help/offline activation. [Qualification](evidence/v201-public-package-qualification.json), [release identities](evidence/v201-release-20261208.json).

Factory profiles/configurations, firmware/libraries, SDK utilities, license material, credentials and raw vehicle captures are excluded. The upgrade-tools ZIP is not a private target kit or a universal installer. It retains exact validation and defaults to no target I/O. Read the [patch upgrade instructions](UPGRADE-2.0.1.md).

Installation and idle timing acceptance are recorded [separately](V2-0-1-INSTALLED-2026-12-08.md). Publication does not extend those measurements to ECU source age, physical scanout, road endurance or other vehicles. No additional car connection occurred during packaging.
