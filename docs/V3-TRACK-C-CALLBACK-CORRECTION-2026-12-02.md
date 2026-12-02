# Track C follow-through: corrected Testability callback mapping

All 61 method-to-callback mappings are now resolved and independently verified by executing the original callback-setup instructions up to their indirect call. This closes the previously explicit 37–61 mapping gap. It does not establish all transitive side effects, network acceptance or a new rendering path.

## Correction

The earlier scanner incorrectly inferred callback order from method numbers. Methods 37–61 do not follow that order. It also expected adjacent loads and missed argument preparation, split ADD/LDR address calculations and direct branches over literal pools. The corrected tracer follows register provenance from the service object to its original vtable, through split offsets and register moves, to BLX. It requires exactly one callback candidate for every method and pins the exact application SHA256.

Native verification uses the original image/vtable and a fixture object/stack in isolated Unicorn memory, with scratch-pointer argument registers. Every run stops before the callback body. This is 61 native call-target checks, not 61 complete service requests. No image substitution, live vehicle traffic or receiver writes occur.

## Corrected mappings

| Method | Slot | Native callback label |
|---|---|---|
| 37 | `0x1e4` | `GetInterface_Version` |
| 38 | `0x1ec` | `GetTestFieldUINT8` |
| 39 | `0x1f4` | `SetTestFieldUINT8` |
| 40 | `0x1fc` | `GetTestFieldUINT8Array` |
| 41 | `0x204` | `SetTestFieldUINT8Array` |
| 42 | `0x20c` | `GetTestFieldUINT8Reliable` |
| 43 | `0x214` | `SetTestFieldUINT8Reliable` |
| 44 | `0x21c` | `GetTestFieldUINT8E2E` |
| 45 | `0x224` | `SetTestFieldUINT8E2E` |
| 46 | `0x174` | `triggerEventComplexE2E` |
| 47 | `0x17c` | `clientServiceActivate` |
| 48 | `0x184` | `clientServiceDeactivate` |
| 49 | `0x18c` | `clientServiceCallEchoUINT8Array` |
| 50 | `0x194` | `clientServiceSubscribeEventgroup` |
| 51 | `0x19c` | `echoUINT64` |
| 52 | `0x1a4` | `echoINT64` |
| 53 | `0x1ac` | `echoUNIT8Array2Dim` |
| 54 | `0x1b4` | `echoStaticUNIT8Array` |
| 55 | `0x1bc` | `echoUINT8ArrayMinSize` |
| 56 | `0x164` | `echoExtendedDatatypes8BitLengthAndTypeField` |
| 57 | `0x16c` | `echoExtendedDatatypes16BitLengthAndTypeField` |
| 58 | `0x1c4` | `triggerEventUINT8Multicast` |
| 59 | `0x1cc` | `clientServiceGetLastValueOfEventTCP` |
| 60 | `0x1d4` | `clientServiceGetLastValueOfEventUDPUnicast` |
| 61 | `0x1dc` | `clientServiceGetLastValueOfEventUDPMulticast` |

## Semantics and limits

Inspection of original callback bodies confirms version/test-field reads and writes, typed copies and existing test-client/event operations. For example, GetTestFieldUINT8 reads object+0x4b4; its setter updates that field and calls its existing notification helper. The array getter copies 0x104 bytes from object+0x4b8. These operations are not a demonstrated graphics-resource registration API. Methods 59 and 60 pass fixed values 0x1388/0x1389 (5000/5001) to helper 0x4058de, which constructs a socket address, receives a reply and copies its first byte. They are port values in this helper, not demonstrated event IDs.

Diagnostic labels are corroborating evidence, not proof that all downstream callees lack graphics effects. Transitive behavior of the client/event helpers has not been exhaustively proven here. This update closes the callback mapping gap specifically; it does not label all Track C investigations exhausted or establish external 408×132 artwork admission. No new scene ownership or image-binding operation emerged from the mappings, so no speculative rendering request was sent.

The earlier partial JSON is preserved. `testability-callbacks-complete.json` supersedes its method/name associations for 37–61. A callback-body excerpt artifact is explicitly limited to prefixes/first branches, not complete control flow.

## Validation and preservation

- 61/61 unique callback mappings and native call-target checks pass.
- The exact 008 application hash is checked before analysis.
- Original firmware and installed V1/V2 are untouched; no car connection was made.
- Source: `tools/v3_evidence_audit/trace_testability_methods.py`.
- Private evidence: `outputs/v3-track-c-2026-12-02/testability-callbacks-complete.json` and `testability-callback-bodies.json`.

## Client helper follow-through

The client activate/deactivate/subscribe wrappers call helper0x40578c with fixed one-byte commands0x6f/0x71/0x67. The echo-array wrapper copies0x104bytes into the caller output, then invokes that helper with0x38. The helper builds a destination with port0x1392 (5010) and address word0x0100007f (127.0.0.1 in memory), and sends the one-byte command as a C string. It does not forward the uploaded echo array as a graphics package in this traced wrapper. This identifies a local test-command producer, not an external named-artwork route. Its local receiving process remains a separate downstream evidence gap; the callback mapping alone does not prove that process's semantics.
