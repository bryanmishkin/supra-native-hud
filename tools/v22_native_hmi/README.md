# Actual native head-unit menu rehearsal

These tools are **offline emulator support**, not installable vehicle components.
The run uses the captured ARM HmiMain3D and native widget/framework libraries.
See `docs/V2-2-NATIVE-RPM-SLIDER-2026-12-07.md` for the current save-on-turn slider and `tools/v22_menu_hud/` for combined verification. The earlier menu-controls report preserves historical failed placement/screenshots.

## Graphics

`packing.py` and `adapt_maps.py` correct native packed PA/SA input and vertex
output placement in the host shader translation. Native arithmetic bodies are
retained. The exact source/translated shader hashes and native finalizer tables
are required. Unsupported entries remain explicitly listed, not guessed.

```sh
python3 -m unittest discover -s tools/v22_native_hmi -p 'test_*.py' -v
python3 tools/v22_native_hmi/adapt_maps.py --help
```

The measured generation adapts 64 entries and retains 7 disclosed exceptions.
Existing C10 image reconstruction is not bit-exact SGX qualification. Factory
background artifacts remain visible in the uncropped captured frames.

## Native input and platform context

`qnx-hmi-controller.c` replaces the controller source **only in a disposable
copy** of the retained bimmulator. It uses native event allocation and the
existing queue's submission/locking. The launcher's identity checks must pin:

* HmiMain3D `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935`
* libhmicom `6ca9f5c1bb4b975d032947510da1b1ab4fffc3baeb3ca13e4d7d808ab29de2e4`

The bridge models absent CID monitor status and controller input-focus
publication. It resolves the instantiated IHmiHome, verifies its vtable/method,
and calls its native enableInput once on the application thread. It does not
call the settings actions, synthesize their results, or replace widget handlers.
These are explicit emulator accommodations; physical DSI/controller delivery
has not been tested. QNX RTLD_DEFAULT is -2, not zero.

`prepare_language.py ORIGINAL_LIBHMIDB NEW_OUTPUT` refuses unknown input and
existing output. Two exact instructions initialize language 2. Native execution
shows that this selects en-UK; the first private metadata incorrectly called
it en-US, and the correction is preserved. Original inputs stay unchanged.

## Rehearsal source and persistence

`prepare_rehearsal.py NEW_DIRECTORY` produces the exact tested source from the
pinned production implementation, adding diagnostic callback messages only.
`rehearsal.cpp` requests the main state once via PluginApp::post/triggerEvent,
then only reads settings and emits observation records. The package has two
test-only XML focus events, 53 and 54; the latter is not used by the new run.
After the chosen saved state remains stable, an exclusive test marker requests
one HMI-process restart from the separate guest supervisor. It does not seed
preference files. The marker is experiment orchestration, not production
recovery logic. The patch supplies private writable /var and that supervisor.

Build using the retained licensed QNX6.5 SDK, compiler
`qcc -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98`, shared PIC,
SUPRA_V22_SETTINGS, captured AppFramework/CoreFramework, then run
`tools/audit_v2_settings.py`. Do not put the rehearsal binary in an install kit.
The exact container invocation, binary, XML, profile and input identities are
in private recovery. No SDK or firmware bytes are included here.

`verify_evidence.py RUN_DIRECTORY --output NEW_JSON` independently checks
recorded action callbacks, fresh-process saved values, distinct HMI identities,
read-only native scene snapshots and original 1440x540 frames. It refuses an
existing report. Image presence/dimensions are not pixel-content validation;
the post-restart RPM image is blank despite native model6700. Visible RPM
restoration remains unverified. The private drivers preserve ordered host input timestamps,
native serial and OTF streams, original failures and QMP framebuffers.

An application restart on the same emulated QNX filesystem is not a complete
head-unit reboot, physical knob qualification, or power-loss persistence test.

## Factory HUD entry qualification

The candidate XML targets factory HUD state583 after native checkbox focus699.
The successful controls/persistence run used the historical Media/Radio entry;
it does not qualify this relocated entry. `v22_headunit_coding_overlay.py
--hud-settings` optionally supplies the two native HUD-installed/checkbox
coding features in a disposable fixture. Its default output remains unchanged.
The native gate then passes, but the Displays582 parent is unavailable and
normal Vehicle settings navigation is disabled. Preserve these failed controls;
do not install the review package or force widget/parent availability.
