# V2.2 native head-unit menu verification

The earlier browser rehearsal did not validate the head-unit menus. This investigation now boots the actual retained Supra HmiMain3D and framework in an isolated QNX emulator. The production settings plugin is discovered, its native XML components are constructed, and the native application becomes ACTIVE. A real native rejection of the package's empty image archive was reproduced and corrected. **Complete visible menu interaction and installation acceptance remain separate requirements.**

## Exact runtime and disclosed environment

The retained Toyota head-unit packages `00002719`, `0000271a` and `00002720`, version `007_095_001`, supplied 27,363 OMAP files. Extraction verified 27,327 manifest checksums with zero missing payloads. Separate hashing verified the original extracted inputs unchanged.

| Input | SHA-256 |
| --- | --- |
| HmiMain3D | `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935` |
| libAppFramework.A.so | `ef2488b007d592301d8f21d9aa60771ad552d06b5e97c29e7813e3946644d820` |
| Original settings plugin | `37095df99f1e5dc6b283b12ac78c6c7556aa8d3a4bd05693084189ca852727ce` |

Both native HMI/framework identities match their retained car captures. This does not establish equality of all installed coding, services and storage.

The emulator source is retained bimmulator commit `bf03f2eed11969c1450a64fe5ba301a5ed128257`. All adaptations are in a private copy. The original checkout, V4 work and receiver emulator are unchanged. QEMU 11.1.3 includes its OMAP5430 patches; an ANGLE/Metal bridge handles host graphics. QNX boots and runs the original ARM HMI. Host forwarding binds localhost, virtual networking is restricted, and no vehicle connection occurs.

The original emulator targets an older BMW F32/ID6-light runtime. Its old coding, HMI controller and resource-library hash checks correctly reject the Supra versions. They were not bypassed. `v22_headunit_preflight.py` records those differences and the overwrite-refusal control.

To supply the missing vehicle coding context, `v22_headunit_coding_overlay.py` creates a separate, exact-hash-guarded **representative F32/ID6-light fixture** from the Supra coding library's own descriptors and native default pages. Ten checked regions change 19 bytes. The source is unchanged; controls verify exact changes, restoration and rejection of unexpected input. The fixture selects the model/theme, US language, 1440×540 display, remote apps and developer menu. It is **not captured installed Supra/J29 coding**. No menu admission, XML parser, assertion or callback implementation is replaced.

The variant-registry asset matches the retained emulator's exact expected hash. Four checked G11→F32 resource references select the staged factory scene assets. Without this, native CameraCrane construction fails and the complete scene is invalid. This fixture and its before/after identities are retained separately.

## Native loading and the actual packaging defect

`native-coded-a` and `native-scene-a` execute the unchanged plugin through native local application discovery. The logs identify `SupraV22Settings`, application 21, creator `CLocalCommAdapter`, native RHMI version ID5, and status ACTIVE. Native component construction includes our checkbox and button IDs and their model/action associations. This is stronger than the earlier isolated callback or browser tests.

The same real loader reports: `ImageDB is not a Zip file, or broken`. The old package contained an empty ZIP consisting only of its end record. `prepare_v22_native_settings.py` now includes one valid, deterministic 1×1 transparent PNG in the declared image database. The text-only menu does not reference that resource; it is not a substitute menu image.

The fresh `native-menu-r2-b` run uses the same production plugin binary and revised archive. It again reaches ACTIVE, and the broken-image-database assertion is absent. `native-menu-r2-load-result.json` preserves native log offsets and the complete OTF input hash. This establishes the package correction in the actual native loader. It does not by itself establish successful focus, rendering or preference writes.

## Graphics execution and remaining fidelity

The initial native run failed EGL context creation. The isolated ANGLE provider subsequently passed a real QNX draw/readback, and HmiMain3D created its 1440×540 surface.

Only 15 old vertex and 10 old fragment mappings matched the actual staged shader bytes. Mismatched shaders were not silently reused. Runtime uploads were matched byte-for-byte against the original assets, passed through the exact native GPU driver's finalizer, then translated with the retained guarded USSE translator and SPIRV-Cross. Initial batch: 33/33 native finalizations and translations. Scene batch: a further 24/24. The first failed fragment invocation is retained; it incorrectly supplied the vertex-only flag and was corrected without weakening opcode guards.

`v22_headunit_shaders.py` checks shader, native allocation and finalizer-table identities before conversion. All derived shader bytes remain private. Successful conversion is not proof of pixel equivalence; fragment sampling/packing still requires framebuffer validation.

The native scene produces actual nonblack factory graphics in `native-scene-a`, but the recorded screen is incomplete, with missing labels and elements. That screenshot is an emulator diagnostic, not a successful screenshot of our menu. Additional runtime shader mappings are tested in the subsequent page rehearsal. The main program, native XML and widget implementation generate all displayed pixels; there is no HTML menu layer or host-rendered menu substitution.

## Native page rehearsal

`tools/v22_native_menu_rehearsal.cpp` is a **separate emulator-only test plugin**, never the install candidate. It includes the production implementation, replaces only its own initialization wrapper, and uses the existing `PluginApp::post` and `triggerEvent` interfaces. Two test-only XML focus events target our existing states 10 and 11. The normal framework receives the requests; the test does not call our action/focus callbacks directly or draw the pages. Its target build and exact-framework import/vtable audit pass with no unresolved strong imports.

This is a normal-framework page/focus test, not proof of physical knob behavior or entry-button insertion. A first read-only-source build failure is preserved; the successful build uses an isolated writable copy inside the retained licensed SDK container. No installed component is rebuilt or replaced.

The result of `native-menu-rehearsal-a` and its bounded framebuffer sequence is recorded separately in the current result section below. Do not infer success merely from its scheduled request or its compiler result.

## Recovery and boundaries

Private evidence lives under `outputs/v22-native-hmi-20261207/`: original input verification, manifests, profiles, source adaptations, build logs, native serial/OTF streams, failed controls, shader captures/finalizer outputs, actual framebuffers and package versions. OTF excerpts are labeled printable records with original byte offsets; they are not represented as a complete OTF protocol decoder. Original raw streams remain intact.

Host adaptations include the retained licensed QNX linker in isolated containers, Bash3-compatible empty-array expansion, restricted networking, an isolated QEMU build and a host ANGLE build. QNX boot/Screen preparation and direct HMI startup are existing emulator accommodations, not a whole unmodified car boot. The old hash-pinned HMI input/controller module remains disabled because its addresses have not been qualified for this HmiMain3D.

Installed repaired V2.1, the V2.2 HUD worker candidate, physical startup/coding/firmware and V4 are unchanged. The native menu remains excluded from installation until visible pages, real action/focus delivery, saved settings, entry placement and relevant target permissions are established. A passing emulator fixture will still leave the installed car's exact coding and physical controller checks outstanding.

## Current result: real native focus, incomplete visible menus

`native-menu-rehearsal-a` executes both scheduled requests in the native application dispatcher. Before the second request, the test observes `focus_before=1`, set only by the original settings focus callback. The HMI then unfocuses state 10 (native state 50000), starts state 11 (50001), reports visible/foreground/focused, publishes `FOCUS=1` for state 11, and records that application/state in its native last-used-state handler. This proves actual native framework-to-plugin focus delivery for the main page, and native focus publication for the RPM page. It does not prove that the RPM callback consumed that second notification: no third readback was recorded.

The bounded sequence preserves 18 actual 1440×540 framebuffer captures. They are black or incomplete/distorted factory graphics, not readable settings pages. The host graphics log records nine unsupported shader-upload failures in this run; native logs also report shader appearance failures. Some unrelated factory home assets were omitted by the staged F32 subset. The resource provider remains on native language 1 despite the US coding selection; its language is unavailable in our English-only text ZIP. Comparing with original factory ZIPs confirms that `en-US.txt`/`en-UK.txt` naming is correct. This is missing emulated language context, not evidence to rename those package files or copy English text under a different language name.

| Acceptance claim | Actual result |
| --- | --- |
| Exact captured HMI and framework execute | Passed in the disclosed emulator |
| Production plugin discovered and loaded | Passed; native application 21 ACTIVE |
| XML widget/action/model construction | Observed in native integration logs |
| Repaired image database accepted | Passed in fresh native package-r2 run |
| Main-page native focus reaches original callback | Passed using normal test-only focus event |
| RPM page native focus published | Passed; callback readback not separately observed |
| Readable pages / correct native layout | Failed/incomplete emulator graphics |
| Knob navigation / checkbox and RPM actions | Not executed in the full native HMI |
| Preference save/reload through native UI | Not executed |
| Physical installation / installed coding match | Not performed |

The next concrete work is to qualify the version-specific graphics/input integration and supply the native language context before attempting visual/menu action acceptance. The old controller's addresses remain rejected; their presence in an older emulator is not qualification for this version. Do not present the saved diagnostic images as successful menu screenshots. All owned emulators were stopped through QMP after collecting evidence.
