# Manual gear follow-up after the V2.1 car session

The numbered-gear source contracts remain CAN0F3 byte5 low six bits and CAN3FD byte1 high nibble, selected by receiver configuration. This follow-up closes a missing native publication step and rechecks the original car observations. **It does not establish a head-unit-readable numbered-gear feed or enable gear in installed V2.1.** No vehicle connection, installation, firmware change, startup change or V4 change occurred.

## Original car observations, rechecked

[The offline log auditor](../tools/audit_gear_observation_logs.py) reads the original `neutral.stdout`, `reverse.stdout` and `first.stdout` from `outputs/v21-car-20261204-160126/gear/`. It validates registered source/destination identities, actual sent requests, payload lengths, truncation and monotonic ordering. Transmission/variant fields remain distinct. Labels are owner observations, not meanings inferred from bytes. D09 responses follow their provider's Get; the log has no wire transaction ID and does not prove stronger request correlation.

| Held selection | Original matched messages | Vehicle05/00/228 | C0/05/D09 Status |
|---|---:|---|---|
| Neutral | 208 | `00`, 187 messages | `070fffffffffffffffffffff`, 3 replies |
| Reverse | 209 | `02`, 188 messages | Same 12 bytes, 3 replies |
| First | 209 | `00`, 188 messages | Same 12 bytes, 3 replies |

All providers resolved to5000 in these windows; client addresses were independently taken from each accepted registration. C0 instances01/03/06/07 returned operation15/payload03 three times each;08/09/0A returned it twice each. These are actual error responses, not silent providers. C0/05's format-valid payload does not distinguish the tested selections. Do not re-propose this same parked D09 test or interpret its first field7 as a validated gear.

Original log SHA256 values:

```text
neutral 01585ac26380d2e083c22070a3250f57ca704ec21c2227158fb8a78ea2788379
reverse 5fbb5c96b77f3c27e0a207e4834e830310e7cd1c625418df59ee4de2fa2cd98e
first   5418cd1fdd8ac72e19299dd5b06f404723ff6d48502a111148b46ee233825a48
```

The prior [source report](V2-1-MANUAL-GEAR-SOURCE-2026-12-04.md) predates this car test. Its “unexecuted target probe / next D09 question” sections are historical. The observation does not prove that every C0 configuration lacks gear, but it rules out using the captured values as this car's numbered-gear mapping. Raw0 from05/228 remains neutral-or-forward; raw2 was observed in reverse. Movement is not a prerequisite: the owner reports the factory cluster displays the selected gear while parked.

## Newly executed automatic receiver publication

[Native verifier](../tools/verify_manual_gear_publication_008.py) extends the earlier fixture, which stopped at `0x142388`. It uses the pinned original GP image and initialized RAM and all128 original synthetic native-source records. It does not call the notification manually or change the retained owner.

```text
descriptor18E, 12 wire bytes
  -> 141112 / native decoder153738
  -> 142388, cache interface39/0
  -> registered notification14ABE2, invoked by native cache update
  -> cached value getter13EB44/142554
  -> external F4 mapped to HMI AC
  -> 191178 / 1910F0 copies the declared10 bytes to AC cache
  -> 1AA354 marks AC pending
```

The descriptor at492EE8, cache binding48D040→D5C894, notification48F900→14ABE3 and F4→AC row165 in B1DA24 are asserted against original bytes. The map has two **32-bit** fields per row. An initial verifier used the wrong16-bit row layout and correctly failed; the actual bytes corrected that fixture assertion, not the firmware.

All128 cases automatically publish precisely the first10 decoded bytes and execute the native pending mark. No added twelve-to-ten conversion exists in this executed path. First gear from the earlier CAN0F3 fixture illustrates the boundary:

```text
wire:       006400640000000100000015
decoded:    640064000000010000000015  (12 bytes)
AC cache:   64006400000001000000      (10 bytes)
```

The source's counter/CRC are at decoded offsets10/11. The published record drops them; the retained SPA checker reads offsets8/9. For this first-gear case it computes CRC33 hex, whereas byte9 is00.

### Actual consumer registrations and retained rejection

The initialized registration pairs are verified, not inferred from nearby pointers:

| Registration address | Callback | Signal |
|---|---|---|
| 238ECE4 | 2C97CE, SPA validator | AC |
| 238E3FC | 23C7A8, gear-widget wrapper | AC |
| 238E404 | 23C7A8, gear-widget wrapper | 17F |

The original owner12121A0/vtable59C8DC still selects SPA17F. After each automatic publication the verifier **separately stages** the registered SPA callback with the actual AC cache. It does not claim a full scheduler run. Native CRC/counter checks run unchanged: all128 cases reject,127 with both repeated-counter and CRC errors, one with repeated-counter alone. This preserves the coincidental CRC match rather than claiming every checksum fails. Each publishes CC diagnostics, none publishes17F. Separately delivered AC leaves the original widget value unchanged.

The fixture models single-thread lock/unlock and log sinks as inert, and models the native memcpy/zeroing boundaries. Parser, cache update, notification, publisher, pending mark, CRC and consumer predicates execute unchanged. No gear flag, counter or CRC is repaired to obtain acceptance. These are laboratory RAM/source fixtures, not the car's current coding. This is not a diagnosis that the actual cluster is broken, a new rendered gear demonstration, or an HU feed.

## Other concrete leads checked

- **Secondary FP consumer:** aggregate5A30 is copied by1085008 through1031FC8 into4C80; getter103212A feeds108784A. The callback is referenced by the concrete configuration113CCC0→113CCF0, whose callback field is113CCF4. Native1087A9C selects an index in the94-entry table113CD50 using the gear enum. Nearby registered paths build sampling geometry and compare sampled values; this supports a local display-supervision consumer, not an established head-unit publication. Exact disassembly and address-construction references are retained. No external service/diagnostic binding was found for this consumer in the inspected chain; this is not receiver-wide absence proof.
- **Jacinto GearboxProgramDisplay callback:** version-matched HUJacintoStage1's1CACCC callback reaches the typed value accessor3DFCA0 and listeners through virtual slot14. This is a static listener path, not a demonstrated producer connecting CAN0F3/3FD to C0/D09. It does not overcome the captured unchanged D09 replies. Package identity is not a live installed-binary match.
- **D031 provenance corrected:** original `car-baseline-2026-11-30-103955/d031-ordinary-read.json` records ECU63, the **head unit**, replying `62d031ff00` to `22d031`. It is not a cluster/receiver response. No gear meaning or handler-to-gear-cache connection was established. Do not propose it as a qualified gear read based on the previous misattribution.
- **Targeted retained-package extraction:** NbtEvoOmapDiagHUHighApp and EthernetDiagnosticsSlaveHU were recovered with exact record offsets/hashes. Their inspected routing evidence did not identify the D031 producer. Two IOC images, selected for different hardware-index ranges, were also retained. Those IOC images have not had their native gear-producer implementation established; raw byte-pattern checks do not constitute that analysis or identify the installed IOC variant. No large archive was reacquired.

## Decision and remaining work

The signal is not an RPM/speed calculation: original native code already provides numbered-gear contracts. What remains unproved is **which source/configuration the physical manual car uses and a legitimate head-unit-readable representation of it**. The automatic publication gap is now resolved within the fixture; its SPA-format limitation is explicit. It does not supply V2.1 with data.

There is no new justified vehicle probe or deployable mapping from this follow-up. Continuing the access investigation requires a concrete HU producer/diagnostic handler tied to one of the identified caches, or original bus/coding evidence identifying the selected route. The untraced IOC implementations remain available but are not yet an actionable gear API. D031 without its handler and another identical D09 observation do not meet that requirement. This is a bounded result, not a claim that every gear-access avenue is exhausted.

Installed repaired V2.1 worker7001ed54… and residentc7f671c4… remain unchanged, gear disabled, with V2 rollback preserved. No movement test, inferred neutral mapping or speculative API is added.

## Reproduction and retained evidence

Private output: `outputs/v21-gear-followup-20261204/`, including native-publication.json, original-log-audit.json, validation.json, initial prototype stages, targeted extraction manifests and disassembly. The initial incorrect map-width assertion and exact correction are recorded in fixture-failures.json. Original inputs remain read-only and outside Git.

```sh
python tools/verify_manual_gear_publication_008.py /private/5ffc-49800000.bin /private/normal-ram.bin /private/native-source-proof-c.json --output /new/native-publication.json
python tools/audit_gear_observation_logs.py /private/gear --output /new/original-log-audit.json
```

Native reproduction needs Unicorn and the pinned source report. Eight additional controls cover foreign source/destination, truncation, length mismatch, unsent requests, distinct transmission/variant grouping and both tools' refusal to overwrite evidence. They pass offline. No vehicle interface is opened by either tool.
