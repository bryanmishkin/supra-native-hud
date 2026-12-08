# V2.2 native head-unit settings — offline preparation

Current reference-car state: [V2.2 installed with native menus](V2-2-INSTALLED-2026-12-07.md). Preparation-only statements below describe the pre-install evidence, not the current installation.

**Current follow-up:** the owner selected the working Media/Radio entry. The [native rotary slider](V2-2-NATIVE-RPM-SLIDER-2026-12-07.md) supersedes repeated100-RPM buttons and passes save-on-turn/Back/application restart. See the [installation review](V2-2-INSTALL-REVIEW-2026-12-07.md) for the exact package and remaining physical checks. The target583 placement, earlier binary hash and fixture-only limits below describe historical work; they are not the current candidate.

The separate plugin implements Performance dashboard On/Off, Enable shift light, Flash shift light, and an adjustable shift-light RPM. The normal V2.2 supervisor/worker consume these same saved preferences. Installed repaired V2.1 and the car have not changed.

## Actual reference implementation

The retained NBT-AAD repository is at `87fd9624f33f7ec02d812ebec02a416a3875a320`. Its `milestone-7/rhmiapp/nbt_aad_app.cpp` registers actions/focus through PluginApp and updates boolean and BasicString models. Its XML uses checkboxes, buttons, separate HMI states and Richtext labels. The Makefile packages a native shared library, manifest, XML, text and image databases. `install.md` places those five files under `/opt/hmi/ID5/data/ro/Plugins/NbtAad`, for discovery at normal HMI startup. This is concrete evidence of a head-unit plugin mechanism, not a receiver graphics API or evidence that our page is already loaded.

Only this relevant plugin architecture was reused. No unrelated upstream firewall, startup, Android Auto or access configuration is part of our candidate. Source attribution/license notices remain in the adapted source.

## Candidate and preference contract

`settings/SupraV22Settings/`, `tools/v2_native_settings.cpp`, `environment/build-v22-native-settings.sh` and `tools/prepare_v22_native_settings.py` create a separate, unapplied package named SupraV22Settings.

| Control | Native IDs | Saved value / consumer |
| --- | --- | --- |
| Performance dashboard | state10, action25, model36 | `/var/opt/supra-hud/v1/dashboard-mode`; supervisor clean withdrawal/resume |
| Enable shift light | state10, action29, model42 | `shift-light-enabled`; worker removes only the light when Off |
| Flash shift light | state10, action24, model34 | `shift-mode`; worker steady/flash mode |
| Shift light RPM | action26 opens state11; actions27/28; text model38 | `shift-rpm`; 1000–7000 in100 RPM steps, default6500 |

Writes are atomic and read back on focus. Unknown/malformed owned setting files are not overwritten. Unfocused or finalized callbacks cannot write. RPM adjustment is limited to state11 focus; the main page owns the three toggles. The worker uses the selected threshold in HudCore before rendering the shift indicator, not merely in the menu label. Turning the light Off retains both saved RPM and flash preference. Settings do not change ECU limits.

The target plugin hash is `37095df99f1e5dc6b283b12ac78c6c7556aa8d3a4bd05693084189ca852727ce`. It is ARM32 little-endian ET_DYN, built with the retained licensed QNX6.5 SDK, qcc4.4.2 ARMv7 GNU C++98. The captured framework ABI/import audit resolves every strong symbol and verifies the43-word PluginApp table and init/finalize slots22/23.

## Executed evidence and limits

- Host tests execute actual plugin callbacks with real preference files: focus gates, atomic save failure, On/Off, both RPM endpoints,100 RPM changes, recreation with persisted settings and delayed post-finalize rejection.
- `verify_v2_native_framework.py --v22` executes the compiled ARM plugin through the captured native framework's registration/maps, event/action dispatch and Parcel bool decoding. The captured HmiMain3D entry validation and factory call block also execute. It records774 boolean model updates and256 RPM text updates, including all256 focus bytes for each state and wrong/empty events. The original one-checkbox binary still passes its legacy control.
- Constructor/object initialization, allocator, BasicString utilities, missing-file/errno, text formatting and model delivery are disclosed fixture boundaries. Successful preference writes are host-tested, not claimed as QNX filesystem execution.
- Worker tests change threshold and light enable state while running, verify the selected setting against actual uploaded shift pixels, cover both steady/flash, first-ON onset and cleanup. The stock paired receiver separately validates displayed complete frames; see the upgrade report.

**Still not demonstrated:** the new factory HUD entry/Back path, physical knob behavior, installed coding and target storage permissions, or full head-unit reboot/power-loss persistence. Readable controls, native widget actions and persisted file readback in a fresh HMI process have since passed at the historical Media/Radio entry; see the current follow-up above.

## Remaining menu trial requirements

A separately authorized head-unit session must first preserve and identify the existing plugin directory, filesystem mount/permission state, runtime identities and HMI discovery/coding prerequisites. The retained source's use of the protected plugin tree does not authorize remounting or changing coding. Establish exact empty destination ownership and rollback before staging only the five candidate files. Preserve all unrelated plugins, installed HUD identities and startup files.

Then verify normal HMI startup loads one Performance HUD entry, both states, focus gain/loss and physical knob events. Check exact saved values, dashboard clean withdrawal/return with factory priority, and preference persistence. Do not raise stationary engine RPM to test the threshold; its pixel behavior is already tested with simulated inputs. If admission fails, retain HMI logs and restore the exact newly added directory/registration state; never overwrite a factory package. This proposal is not an executed installation procedure.
