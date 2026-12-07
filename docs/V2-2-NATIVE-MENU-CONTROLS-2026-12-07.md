# Native head-unit menu controls and persistence — 7 December 2026

The actual captured QNX HmiMain3D now renders readable Performance HUD menus, handles controller rotation/click/Back through its native widgets, writes all four preferences, and reloads them in a fresh HMI process. These are original emulator framebuffer captures, not the earlier browser mockup. Installed repaired V2.1, V4 and the car remain unchanged.

## Inputs and disclosed emulator context

This extends [the original native loader/focus test](V2-2-NATIVE-HMI-EMULATION-2026-12-07.md), preserving all its failed controls. The exact HmiMain3D (`fe770d19…da935`), AppFramework (`ef2488b0…20`), original runtime and representative F32/ID6-light coding fixture remain as documented there. This is not a whole unmodified vehicle environment or an exact installed coding match.

New accommodations are confined to the disposable emulator:

* Correct the native shader interface packing in the host graphics translation.
* Initialize missing resource-language context to native language2, observed loading `en-UK.txt`. The original private adaptation JSON incorrectly described it as en-US; the correction is retained alongside the original metadata, with unchanged patched bytes.
* Replace old-version controller addresses with exact-input-qualified addresses. Allocate native controller events and enqueue them through the existing native queue.
* Model absent CID hardware status and input-focus publication. Resolve the instantiated `IHmiHome`, verify vtable `0x02c068d8` and method `0x002f7114`, then use its native input-subscription method once on the application thread. Native widget handlers and admission checks remain intact. This is not a physical DSI/controller test.
* Supply private writable `/var` on the emulated QNX filesystem. Production preference paths and atomic-save code are unchanged.
* Use a separate rehearsal plugin with diagnostic callback messages, one normal-framework main-page focus request, periodic readback, and an experiment-only restart marker. No settings action is invoked directly; the host sends controller input, not replacement model values or menu pixels.

The target rehearsal binary is ARM32 little-endian ET_DYN, built with retained licensed QNX6.5 `qcc 4.4.2,gcc_ntoarmv7le_gpp`, C++98, shared PIC. SHA-256: `e49b3d82bea48fd0c7a44ecc65cea5975197fa808e91f17e695e2196a3eefd6b`. Its import/ABI audit passed against the retained target libraries, with no unresolved strong imports. This test binary is excluded from installation.

## Graphics correction

The native finalizer describes **packed scalar words**, not one vec4 per logical varying. Table44 row order and word count place half-precision colour and sampled texture in PA0, followed by fade data in PA1. The previous adapter also discarded the high-half destination offset in table54; that lost opacity. Vertex outputs similarly occupy sequential words after position.

The reproducible adapter corrects those interfaces while retaining the translated instruction bodies. Actual generation: **64 mappings adapted,7 explicitly retained**. Three focused regression tests cover the observed native text contract, opacity packing, malformed/overlapping entries and preservation of translated arithmetic/output. The generated shader hashes match the independently developed private versions.

The text, checkboxes, focus highlight and RPM controls are readable. Some factory background artifacts remain; one native program also reports a shader-version link mismatch. The retained C10 image and floor reconstructions are not bit-exact SGX qualification. Screenshots are uncropped and preserve those defects. This is not a claim that every factory scene is visually correct.

## Native actions and persisted values

Run `menu-persist-i` boots the captured HMI with the instrumented production settings implementation. The native input-focus subscription was the missing input step: before it, Speech/Entertainment saw events but the Home widget handler did not. The corrected subscription allows the actual framework to route them to the plugin.

| Action | Measured native result |
| --- | --- |
| Click Performance dashboard | Checkbox clears; `dashboard-mode` becomes `off` |
| Rotate and click Enable shift light | Checkbox clears; `shift-light-enabled` becomes `off` |
| Rotate and click Flash shift light | Checkbox sets; `shift-mode` becomes `flash` |
| Open RPM page | Native main unfocus and RPM focus callbacks |
| Decrease / increase | 6500→6400→6500→6600→6700; displayed labels and saved decimal values change |
| Clockwise / counterclockwise | Native focus moves between controls |
| Back | RPM→main, with correct focus callbacks |
| Fresh HMI process | Reads `off`, `off`, `flash`, `6700`; visibly restores the three checkboxes and accepts further input. The RPM scene reports6700, but its post-restart screenshot is blank |

The experiment supervisor waits for native saves, terminates only its initial HMI PID, verifies it is gone, then launches the same executable/arguments against the same filesystem. Original PID577574; fresh PID577575. No preference file is seeded between processes. The original RPM screenshots visibly show6500,6600 and6700 before restart. Image `11-rpm-after-restart.png` contains no RPM text, although its paired native scene reports `Shift light: 6700 RPM` and the callback confirms RPM focus. This capture does **not** establish visible post-restart RPM rendering; it may be an unsettled transition, but that cause is not proved. The final visual review retains it as a failed screenshot, without rewriting the earlier host-driver success marker. Images10 and12 visibly show the restored main-page checkboxes. The saved settings survive this **application-process restart**; a full head-unit reboot and physical power-loss persistence are not demonstrated.

The first host persistence assertion mistakenly expected literal `0` in the enable file. The production format is `off`; the original failure is preserved. Corrected readback verifies the same fresh process, without reseeding or repeating saves. The evidence verifier also excludes unrelated graphics smoke-client handshakes from its HMI process-identity count.

## Entry placement

The first successful action/persistence run retained the prototype's Media/Radio entry (`insertStateID=20`, after focus2270). Native Radio shortcut→Performance HUD→Back passed there. The owner correctly requested that the final entry live beside the existing factory HUD settings instead. That earlier location was an emulator test shortcut, not a product-placement decision.

The exact native Displays registration constructs the Head-up display entry with target583 (`0x247`); the retained HUD layout40549 identifies its first checkbox as focus699. The V2.2 source XML now targets state583 after699. The historical V2 XML is untouched. **This placement remains unqualified.**

Two distinct native placement controls are preserved:

* `menu-hud-j`: original representative coding does not instantiate HUD state583; the native state manager rejects the focus request. The first capture driver checked only periodic readback, so its “HUD_PARENT_CAPTURED” marker is not a successful placement assertion. Its captured pixels are the factory home page.
* `menu-hud-k`: the exact native gate was traced from HMI `0x8aa978` through application variant `0xc788`, IVA `0x5209`, and VA `0xb13` (`va_HUD_VERBAUT`). Native checkbox focus699 is exposed by VA `0xb19`. Optional `--hud-settings` changes only those two default-page bytes relative to the previous coding fixture; the original remains hash-checked. Native page300c maps to key16. The default fixture remains byte-identical and an unknown input is refused. No native menu predicate or parent relation is patched.

The second run removes the missing583 condition but the state manager reports `No activity found for requested parent state -1 (current 582)`. Controller navigation reaches the actual My Vehicle page; its Vehicle settings and iDrive settings rows are disabled and show “Function currently not available.” The entry cannot be qualified through that parent. The native `ICarStateInfoRegistry` and `ICarMenuEntryMenuProviderService` are loaded/started. Power state0 and missing vehicle services are observed; neither is proved to be the sole cause. The next specific emulator requirement is resolving the factory Displays582 parent/menu-provider availability using the initialized state registry, its native power/clamp inputs and parent-registration path. Do not force a parent or enable a widget and call that normal factory navigation.

The generated review package records the new placement and this failed gate. It is not an installation kit. The action/persistence result from run I remains valid at its historical entry, and does not establish the new entry/Back path. Native location-test screenshots are retained without relabeling them as successful settings pages.

## Evidence and reproduction

Implementation: `tools/v22_native_hmi/`. Original settings logic and HUD-worker binaries remain unchanged; the package placement change is separate. Native inputs, ELF/code analyses, finalizer tables, generated shaders, profiles, built components, failed trials, serial/OTF streams, controller timestamps and original 1440×540 screenshots remain private under `outputs/v22-native-menus-20261207/`.

Failed controls include the old version guard, overlong macOS socket path, missing text/fade packing, absent input subscription, and an incorrect QNX dlsym handle in an interrupted rehearsal. None is relabeled as successful. The portable preparation reproduces both tested C++ files exactly; language adaptation reproduces the tested library hash and refuses unexpected inputs/existing outputs.

`verify_evidence.py` audits the recorded callbacks, changed states, separate processes, saved-file readback and paired native-scene/screenshot evidence. Tests run serially. Only owned emulators are stopped through QMP. No car connection, installation, physical RAM access, service restart, coding/startup change or receiver firmware modification occurred.

Before vehicle installation: verify intended entry placement against the installed coding, target directory/ownership and persistent storage permissions, physical knob entry/Back behavior, worker consumption of all preferences, and normal reboot restoration. A rehearsal binary, modeled platform focus and successful compile are not installation acceptance.
