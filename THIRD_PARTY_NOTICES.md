# Third-party source

## Experimental MOST diagnostic transport

The read-only candidate in `src/factory_diagnostics.hpp` uses the tunnel envelope
documented by **inotbarnacle / ID6 Apps contributors**, in
`source/docs/MOST.md` and `source/native/src/most/most_proto.c` of
`inotbarnacle/ID6_apps_prerelease`, retained revision
`25bfa75` (full identity and file hashes retained with the investigation).
It uses our existing NBT-AAD client; the upstream diagnostic workers are not
installed. The original reported vehicle is a 2018 BMW 320i, not this Supra.

MIT License — Copyright (c) 2026 ID6 Apps contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## PiP research credit

Credit to **[ryseek](https://github.com/ryseek)** for the G30 cluster PiP implementation and investigation of the native Screen/APIX pixel path, picture metadata, and DisplaySink handling. The reference reviewed is [PR #232](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/pull/232), branch `g30-cluster-map`, pinned at [`a0242e1c30d17b138845c18d6bf86ae0cd99ead6`](https://github.com/ryseek/Supra-iDrive6-Android-Auto/tree/a0242e1c30d17b138845c18d6bf86ae0cd99ead6), with discussion in [issue #226](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/issues/226).

Credit also to **Sq00ky / nanaisu and the Supra-iDrive6-Android-Auto contributors** for the upstream project. The G30 branch is a research reference, not proof of a larger Supra windshield surface. Its native video profile explicitly pauses for the HUD destination; its default J29 profile does not enable PiP video. The initial source review incorporated no code. The subsequent scoped adaptation below preserves source attribution, the PolyForm Noncommercial 1.0.0 license, and required notices with the reused code and distributed packages.

Subsequent experimental implementation: `vendor/ryseek-pip/` now contains the two scoped native Screen/metadata headers from the pinned revision, with their license and required notice. `tools/pip/` supplies a separate Supra experimental profile and bounded marker wrapper; `tools/pip_trial.py` adapts the detailed-maneuver reference shape. These experimental adaptations retain the source credit and PolyForm Noncommercial terms. They are separate from V1 and are not vehicle-validated.

## Existing vendored source

`vendor/nbt` is a scoped extract from Sq00ky/Supra-iDrive6-Android-Auto, commit `87fd9624f33f7ec02d812ebec02a416a3875a320`.

Required Notice: Copyright (c) 2026 nanaisu - NBT-AAD (https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)

Its PolyForm Noncommercial License 1.0.0 is included at `vendor/nbt/LICENSE.md`. Keep the license and required notices with copies. Local adapter changes are described in [historical compatibility notes](docs/history/COMPATIBILITY-RESEARCH.md). The installed persistent path and current target limits are described in [COMPATIBILITY.md](COMPATIBILITY.md). Original project files are supplied for this private personal project; this repository does not add a public license grant for them.

The QNX SDK, vehicle runtime libraries, archived installers, license utilities and license material are not part of this repository. The reference HUD project was inspected separately; its unavailable HUD-specific drawing source has not been represented as our source.
