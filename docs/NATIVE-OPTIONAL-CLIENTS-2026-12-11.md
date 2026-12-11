# Native two-client verification and upgrade candidate — 11 December 2026

**The retained native MOST service accepts separate RPM and optional clients,
including their overlapping Vehicle controller registration.** Its observed
replies also pass through the production feed's destination/role filters. A
matched upgrade/rollback kit is prepared and rehearsed offline. It remains a
review candidate: real native DSI startup, shared-service scheduling and QNX
helper execution/cleanup are not yet qualified.

Installed/public **2.2.0 = internal 2.4.6-rpm-display remains unchanged**. This
work started from `5116b0d7b832f82e3982583ceee88091c2daf64e` on the isolated
`feature/rpm-send-isolation-20261211` branch. No production C++ source, candidate
binary, car, menu, preference, startup file, firmware, release or V4 work changed.

## What executed natively

`tools/verify_native_optional_clients.py` loads the retained hash-pinned ARM
`most` executable and six libraries, performs ELF relocations and invokes their
actual constructors/registry/factory/handlers. It does not install a substitute
service, alter an admission predicate, or use the similarly named routing class
as the MOST server.

The executable's native initialization builds 13 component registry rows.
Native `CHBComponentMux::loadId(5)` selects factory entry 3 and constructs the
MOST subsystem and registered `DSYSMOSTServer`. Its actual service vtable is
`0x19c130`; its owned inbound router has vtable `0x19c270`, whose observed entry
is `0x130c0c`. The constructor itself supplies those bindings. These addresses
identify pinned input code; they are not asserted external interfaces.

The fixture explicitly supplies one framework thread/context, OS allocation,
TLS, singleton initialization guards, thread/timer handles, logging, mutex and
event-enqueue boundaries. It reuses `runtime_fixture.py` and `backend.py`;
their CPU/TLS/configuration initial values remain modeled. The real framework
initializers establish separate component/proxy TLS keys and invalid-address
sentinels. Native assertions remain active. Time, scheduling, allocation/free
and target process execution are not qualified by this CPU fixture.

Requests begin as native generated **decoded CHB request events**. Inbound
messages begin as native decoded `MessageType` objects. The terminal event
enqueue is recorded and modeled successful. This is not a complete head-unit
boot or a native DSI socket connection between our compiled clients and the
service. The byte-stream constructor probe remains incomplete; it encountered
an unresolved framework console dependency after an incorrectly framed input.
That failure was retained, not bypassed or counted as transport acceptance.

| Executed operation | Result |
| --- | --- |
| Normal registrations for `SupraFactoryRpm` and `SupraFactoryDiagnostics` | Two distinct native owner objects and correlated registration replies |
| Returned identities | Client IDs 1/2, logical addresses `0x2001`/`0x2002` under this fixture's native default subnet configuration; not installed-car addresses |
| Controller registration | RPM owns `0x0500`; helper owns `0x0500` and `0x06f0`; both retained concurrently |
| Repeating helper controller registration | No duplicate owner/key change |
| Incoming RPM, helper-addressed RPM, sport units/scales/percentages and diagnostic-read control | Native router retains destination and all decoded fields/payload; two notification queue copies per input in this fixture |
| 16 alternating RPM/sport request pairs | 32 native TX-message constructions, preserving distinct client IDs |
| Native outgoing header | Service uses its configured subnet source and a separate client-ID field; client logical address is not automatically the downstream wire source |
| Explicit optional-owner unregister | Helper removed; RPM owner remains; late helper-destination reply produces no notification |
| RPM after helper removal | Reply still routed and one more native TX message constructed (33 total) |
| Explicit remaining-owner unregister | Client map empty; late RPM-destination reply produces no notification |

Native TX construction is not a provider reply or completed physical transport.
Map removal is not proof of process-death handling, diagnostic cancellation or
heap reclamation. The fixture does not run real free/mutex/scheduler operations.
Do not enable helper respawn from this result.

## Production callback check

`tools/check_native_optional_replies.py` re-encodes the observed decoded native
events into the existing DSI payload layout and feeds **the actual
`src/factory_rpm.cpp` callbacks**. This is a separate, explicitly bridged check,
not automatic native transport delivery. The native source report is hashed.

Twelve queue observations from six incoming controls passed. The production
registration callback emits the expected controller keys for each returned
identity. The main client accepts its 4,000 RPM control and ignores the helper's
8,000 RPM control; the helper never accepts RPM. Unrelated fan-out does not
advance the main RPM timestamp. HP/TQ decode only in the helper (403.2/320 for
the disclosed control), and valid replies drain its pending sport properties.
The existing allowlisted diagnostic-read response completes only the helper's
single diagnostic owner. Explicit helper detach invalidates optional values
without invalidating main RPM; replay after detach cannot resurrect them.

Vehicle/diagnostic registry addresses in this callback check are separately
disclosed historical fixtures, not recovered fresh registry traffic. These
controls do not prove ECU availability, acquisition age or calibrated power.

## Fast path preserved

Production source and worker bytes are unchanged from the preceding isolation
result, so no timing benchmark was repeated. RPM retains its separate client,
10 ms request spacing, callback cache/wakeup, original receipt timestamps,
300 ms freshness guard and immediate first-on flash. No notification-only feed
or longer polling interval was substituted.

The prior actual-host-process/loopback run measured 53 pixel-correlated
crossings, **20.871 ms maximum crossing-to-selected-cue time**, 21.161 ms maximum
modeled source age and 17 ms maximum reply gap; none exceeded 50 ms in those
finite cases. They remain host-fixture measurements, not timing from this native
service execution or an optical/ECU-age guarantee. See [the implementation and
measured cases](OPTIONAL-SEND-ISOLATION-2026-12-11.md).

## Upgrade and rollback prepared

The private review kit pins installed internal 2.4.6 as its baseline and
2.4.7-optional-isolation as its candidate. Only the worker differs. Supervisor,
all eight settings, permanent enable, My Vehicle menu/XML, handoff hook and
startup/firmware inputs are preserved. The old completed transaction is never
overwritten or reused against the wrong baseline.

The existing production file-transaction controller passed **38 interrupted
forward/rollback cases**, preserving **26 protected paths**. The count is lower
than the prior pair update because the supervisor is identical and requires no
swap. Unknown baseline bytes and a foreign fault marker refuse changes. Eight
existing permanent-startup regression tests also pass. Target process health,
mounts and runtime checks in this host rehearsal are disclosed models.

Both packaged artifacts pass the retained ARM/QNX static dependency/import
audit. The worker is the already-built artifact, not a fresh untested rebuild:
`aaebb74520324b37d2e915d42d0a8bc0e87f53d3ca9ae636f4aa0247524ae250`.
The exact current worker rollback is
`ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a`.

The package CLI refuses target execution before opening a connection; all six
tested execution phases refused. Offline transaction rehearsal does not remove
that qualification gate. [Review-kit requirements](NEXT-OPTIONAL-UPGRADE-2026-12-11.md).

## Precise remaining decision

The native decoded-handler coexistence concern is resolved for the pinned
inputs and modeled framework context. **The next upgrade is prepared for review,
not yet ready for permanent installation.** Two runtime requirements remain:

1. Real native DSI startup/attachment and shared-service progress with both
   processes. This serial handler fixture cannot establish whether a blocked
   optional send also delays the common server/provider. A mutex/thread in a
   separate application process does not isolate a shared server.
2. QNX same-executable helper startup, snapshot channel, parent/child ownership,
   pending-reply handling and bounded shutdown/reaping. Static imports and host
   process rehearsal do not execute these on QNX. Explicit service unregister
   does not substitute for process-death/disconnect cleanup.

The next executable qualification is a bounded, separately authorized native
runtime check of those two real clients, identities, RPM progress and exact
cleanup before any permanent upgrade. Installed 2.2 remains untouched. No
receiver experiment, new full-area HUD path or physical deployment is implied.

## Evidence and reproduction

Retained `most` SHA-256:
`b114af0fed2a02a89245c133b79f68e0df0120084b5b67ab1fb4abba444af511`.
The seven exact input identities and source/report/package hashes are in the
[sanitized ledger](evidence/native-optional-clients-20261211.json). Their scope is
retained input matching, not a newly verified hash of every installed component.

From this checkout and the retained analysis Python environment:

```text
python tools/verify_native_optional_clients.py --out NEW_PRIVATE_NATIVE_DIRECTORY
python tools/check_native_optional_replies.py --native NATIVE_REPORT_JSON --out NEW_PRIVATE_CALLBACK_DIRECTORY
python tools/prepare_optional_upgrade.py --help
PYTHONPATH=tools python tests/rehearse_stability_package.py --kit PRIVATE_REVIEW_KIT --out NEW_PRIVATE_REHEARSAL_DIRECTORY --preferences RETAINED_SETTINGS_JSON
```

Failed constructor/context attempts, the incomplete byte-stream probe, corrected
event-offset and outgoing-header expectations, and an over-scoped inner-handler
negative control remain private. The latter does not establish a transport
validation property. No production predicate was weakened to make a test pass.
Original firmware/library inputs are rehashed; raw disassembly, probes, binaries
and private rollback stay outside Git. The verified recovery archive preserves
failed as well as passing evidence.

### Recovery verification

Engineering commit `fdf5bd64253fc62d9d7d581441c5fff502876c5b` is pushed on the isolated feature branch. The owner-only Drive archive was downloaded and verified: 27,273,760 bytes, all 254 manifest members, SHA-256 `7e5b43296c5d700a6799ebcdcbd1653e1b8addca7a56316f1ce6f90746cbb0ce`. It includes exact native inputs, failed probes, target review kit/rollback, original settings snapshot, source snapshot, incremental Git bundle and the previous isolation recovery archive. The subsequent receipt-only checkpoint is not retroactively part of that archive. All 17 baseline/candidate files in the completed installed-release kit reverified unchanged; the original `v2-ux` checkout and unpublished menu directory remain untouched.
