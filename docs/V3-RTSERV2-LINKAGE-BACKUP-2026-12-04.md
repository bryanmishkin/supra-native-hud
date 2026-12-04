# Verified compiler linkage recovery

Engineering commit: `57578889798c2f87ccf58934af93e23348f64892`, pushed to `v2-ux`.

[Private Drive recovery index](https://drive.google.com/file/d/18m98D6DWg2rNhUBSgCezXM6HfItbYX1w/view?usp=drivesdk) contains all four part URLs, identities and restoration instructions.

Reconstructed archive: `supra-v3-rtserv2-linkage-evidence-2026-12-04.zip`.

- Size: 219,910,511 bytes.
- SHA-256: `b60e925b64676365a1ec8131c772b9c97ea0be89ff6e0c521192c44cbf6f9b0a`.
- MD5: `bef451a514c9ba6aae88082423fe3cba`.
- 3,315 mapped files / 3,013 unique hash-addressed payloads. Every payload was read back from the local ZIP and checked by size and SHA-256.
- Incremental Git bundle verified against base `abb20720868cd66d4a7793a3e336f3f566d7f57b`; exact engineering source included.

| Part | Drive file | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| 001 | [part 1](https://drive.google.com/file/d/13lYHz9x2xqKgxQsvAYQGBmcPr6KNIu4j/view?usp=drivesdk) | 67,108,864 | `51fe7926cf64db942869af908d2b45186e65de0ce46ef8a42f682ddbb68c733a` |
| 002 | [part 2](https://drive.google.com/file/d/1ig2G-m8XdohL6GWNvJIV2NPm1O-A83x7/view?usp=drivesdk) | 67,108,864 | `0d0310372fd3eb6167c2206cba5bad8c00635b2f97119fcb3381469121da4408` |
| 003 | [part 3](https://drive.google.com/file/d/1lGppNnC7lySCIA4sjTXPyP7GFWdGqHsS/view?usp=drivesdk) | 67,108,864 | `daebd31b1f861b61601589ee6d8858c595603ad540cfe2f97c22f0aca507a03a` |
| 004 | [part 4](https://drive.google.com/file/d/14N_b11VR7lRv2RMUGlJeZJvJPLEwHSaZ/view?usp=drivesdk) | 18,583,919 | `48fba7186fe04e9324d45fd64b3e7f08e3afb698815a2fb290c2c159aecb89ec` |

Drive readback verified each part's size, SHA-256, MD5, existing parent and owner-only returned permission entry. The recovery index was separately verified the same way. No sharing changes were made.

Concatenate numbered parts in ascending order as binary bytes. Verify the reconstructed archive's size and SHA-256 before opening it. `MANIFEST.json` maps each private path to a hash-addressed payload, size and file mode. Restore only into a fresh private workspace; verify every payload and preserve recorded modes. The link file's absolute Wine path assumes the recorded mount layout; another installation must use the normal vendor linker again.

The archive retains all 3,238 compiler files, exact acquisition/source identities, matched documentation, the exported linked IDE, native GUI screenshots, failures, both client runs, source snapshots, runtime configuration/package inventory and independent audits. The source installation's license configuration was excluded. No keys or credentials were added. Proprietary tools stay outside Git.

Restore the prior [host evidence archive](V3-RTSERV2-HOST-BACKUP-2026-12-04.md) for the independently pinned Git tree and original owner package used by the auditor. Original receiver and emulator inputs remain in the earlier verified dependency archives. The Wine Docker image is retained locally; its full image bytes are not duplicated here. This turn's dedicated container was stopped after exporting its linked IDE and evidence; unrelated containers were not stopped.

The [measured result](V3-RTSERV2-LINKAGE-2026-12-04.md) is normal installation linkage followed by an actual `rtserv` license failure. This recovery archive is not evidence of a receiver handshake, application loading or physical V3 activation.

## License-options follow-up recovery

Engineering `f1d7d7071e10aa8c69179fd0e054be7313478954` is saved in [this private incremental archive](https://drive.google.com/file/d/1yh-WCc6vzreoy5syNmzF_K_jpnTuZxa5/view?usp=drivesdk). It retains the matched licensing manual and identity, original public request pages, parsed temporary/ARM/MULTI6-7 choices, scoped local-search result, report and a Git bundle based on `ccda07aca05e39d23228a8cd1336f3e35de9e341`. All14 files passed local ZIP readback; Drive size666,705, SHA-256 `f09ccc62e1b9100abe0f7a60c5b60e7436b89001c85d826460607306d8a1604b`, MD5 `3d41a6e0012b1ba7df1090e3ed9890b2`, parent and owner-only returned permission entry were verified. No license acquired, form submitted, new target execution or vehicle change.
