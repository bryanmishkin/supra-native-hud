# Factory metric correction installed — 9 December 2026

The worker-only correction is permanently installed on the reference car. The owner performed one normal iDrive restart and confirmed normal HUD return, then confirmed boost and gear values after guidance ended. Post-restart checks verified the corrected worker, advancing RPM and heartbeat, unchanged menus/preferences, and preserved permanent enable. Access was closed at18:47:54Z; the owner subsequently confirmed being back inside.

This exact installed internal2.4.1 build is now public2.1.0. Installed worker SHA-256 is `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`. Exact previous-worker rollback is `0e2cf7dadc91ddc6b192b500f9f062ea4b8204f0cd763d4e38f54377a4ec862a`. Supervisor remains `bef7f6faff2c648566ac0959dc0c93a65a845d73ce3317793a85c5af0f2805af`.

## Transaction and preservation

The session first preserved original log outputs:199 commands and8,250,966 output bytes, with a local hash manifest. The installed baseline, unchanged native menu and HMI runtime were checked against the pinned kit. Both candidate QNX self-checks passed before stopping the current HUD. Cooperative cleanup passed and the owner confirmed a clear normal display.

The existing controller staged exact rollback/candidate inputs, replaced only the worker, and used normal permanent `activate`. No one-boot trial was armed. All eight saved preference/permanent-enable files matched byte-for-byte afterward and again after restart. Native menu files and supervisor matched their original identities. No receiver firmware, factory startup file, coding, or user preference was changed. The exact rollback stage is deliberately retained.

The owner requested a short update, so no full reinstall, five-minute stability run, additional popup exercise, or menu-selection change was performed. Existing access sessions and local forwarding processes were closed; this does not claim that the vehicle's temporary SSH service was separately disabled.

## Actual corrected-worker observations

The post-restart pressure journal contains330 factory diagnostic replies over21.606seconds:110 each for absolute pressure4205, ambient pressure4201 and manual gear5940. All110 pressure pairs were valid; no failed pair appears in that retained window. Reply durations were43–79ms,52–78ms and48–78ms respectively. Last pressures were99.164063/99.046875kPa, approximately0.017PSI gauge at idle. Gear returned verified neutral (`0c`).

The final separately bounded rendering journal contains296 valid manual-gear records and107 selected frames. Recorded RPM receipt-to-selection-ACK latency was13ms median and25ms maximum. These journals cover different windows and were analyzed separately; repeated health-check snapshots were not added together. Both selected final files contain complete decodable records. Earlier snapshots and any partial trailing records remain in the private evidence.

This confirms actual production-worker use of the factory connection for boost and gear, rather than only a standalone service probe. It is not an ECU-source-age or windshield-scanout measurement.

## Cold-start follow-up and remaining road test

ENET was attached during this installation and restart. After leaving the session, the owner reported “Cold start worked” in response to the planned cable-free check. [Owner evidence](evidence/factory-metrics-cold-start-20261209.json). This confirms the owner-observed condition; it is not a machine-captured cold-start trace. Road testing remains next. The architecture now selects the factory MOST route, whose metric sources were accepted in the [earlier car probe](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/FACTORY-METRICS-CAR-2026-12-09.md). Do not describe the attached-cable restart as a cable-free cold start.

Oil temperature, coolant temperature, voltage, road speed and atmospheric pressure all replied successfully in that earlier probe and passed corrected-worker captured-timing tests. They were not selected during this final installation check because saved settings were preserved. Their displayed behavior under the newly installed build still needs ordinary-use confirmation. Continued road reliability and every failure/recovery scenario are not established by this short idle window.

Implementation and offline validation: [factory metric correction](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/FACTORY-METRICS-FIX-2026-12-09.md). Exact transaction and future rollback inputs: [worker-only kit](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/NEXT-FACTORY-METRICS-UPGRADE.md). Machine-readable sanitized facts are in [installation evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/evidence/factory-metrics-installed-20261209.json); original outputs remain private.

## Recovery verification

Sanitized installation evidence was pushed at `6ab91af8b5c75f74d9cb8e4631a41ee638c33eca`. The private installation archive passed downloaded SHA-256, ZIP integrity and all1,733 member hashes; permissions are owner-only. It contains original session outputs, exact rollback/candidate kit, command records and an incremental source bundle requiring engineering commit `13ae1399c67360d446726e1b7b2a73119517dcf8`. [Recovery identity](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/evidence/factory-metrics-install-recovery-20261209.json). The earlier implementation/probe archive separately passed all1,706 member hashes.
