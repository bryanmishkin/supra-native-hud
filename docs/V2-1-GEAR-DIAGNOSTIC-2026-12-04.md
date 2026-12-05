# Manual lever-sensor diagnostic candidate

The new actionable candidate is **DME12, read `22 59 40`**, named `GbxPos_numLvrPos` in the pinned DME8xx diagnostic definitions. It is a manual lever-sensor bit field, distinct from the previously observed Vehicle05/228 enum. A strict decoder, bounded observation tool and connection to the existing V2 pixel renderer are implemented and tested offline. **No original Supra reply to this request exists in the inspected evidence. The feed is not yet qualified or enabled.**

Installed repaired V2.1 and its disabled gear mapping, exact V2 rollback, V1, V4, startup and firmware remain unchanged. No vehicle connection, deployment or request occurred this turn. The current code is an isolated observation/decoding candidate, not an installation release.

## Source and applicability

Pinned source repository: `emdzej/ediabasx-docs-sgbd`, revision `b644de8fbfbb4b207f57794e3c7894dc1dc58627`. Its decoded diagnostic descriptions identify:

- [DME8xx status table](https://github.com/emdzej/ediabasx-docs-sgbd/blob/b644de8fbfbb4b207f57794e3c7894dc1dc58627/docs/sgbd/dme8ff_r.md): DID5940 is a single unsigned byte from the lever-position sensor. SID22 is an offered read operation. DID4150 is a larger sensor-status record; DID5881 is an internal/current-gear value.
- [B38/B48/B58 description](https://github.com/emdzej/ediabasx-docs-sgbd/blob/b644de8fbfbb4b207f57794e3c7894dc1dc58627/docs/sgbd/dme_bx80.md): the same named sensor has engaged, synchronizing, neutral-gate and unlearned encodings. bx81/bx82 preserve those encodings. **Their4150 field width differs from dme8ff_r**, so the observation tool retains4150 raw instead of guessing an offset or length.

`tools/verify_manual_gear_definition.py` pins both description hashes and independently parses the read identifier, field width and17 documented position cases; all agree with the decoder. These are decoded diagnostic definitions, not an execution of the installed DME. The retained16November ECU12 F101 response identifies HWEL00003dde3.19.22, BTLD000048dc1.45.1, SWFL00005d5570.130.5, SWFK000097e970.130.3 and CAFD000027420.185.115. Its response SHA256 is `ed2f4f5aa3d632b0de52b0ef08ccf83ed1dd1ae76169cd4e7f88a9753fa19339`. This is a historical identity, not a fresh observation or a proved match to the public SGBD revision. The tool refuses a changed identity before requesting sensor values.

Only the small index and four diagnostic-description files were acquired. No ECU executable, giant firmware archive or proprietary tool installation was downloaded. Private source copies, URLs and SHA256 values are retained in `outputs/v21-gear-diagnostic-20261204/public-sgbd/`.

## Implemented path and validation

`src/manual_gear_candidate.hpp` accepts exactly `62 59 40 xx`. It is not included by the installed worker. Candidate decoding:

| Raw sensor byte | Candidate meaning |
|---|---|
|81,82,84,88,90,A0 | Engaged gears1–6 respectively |
|C0 | Engaged reverse |
|03,0C,30 | Neutral at the three lever gates |
|01,02,04,08,10,20,40 | Synchronization/transition; do not display an engaged gear |
|3F | Unlearned; unavailable |
|Other values | Unrecognized; unavailable |

The decoder requires explicit mapping validation for display and otherwise returns unavailable. The test explicitly opts into the **synthetic** mapping; production defaults remain false. Freshness is300ms, with future timestamps rejected. Invalid/negative/new malformed replies replace previous validity instead of retaining a convincing old number.

Tests execute all256 bytes through the C++ decoder and unchanged230×36 V2 renderer under address/undefined-behavior sanitizers. Eight distinct rendered states (N/R/1–6), all three neutral gates, transition/unlearned/invalid blanks, disabled mapping, malformed prefixes/lengths, stale and future timestamps pass. This is host-rendered source-to-pixels evidence, **not a receiver-emulator screenshot or vehicle data**. The labeled contact sheet and per-frame pixel hashes are private under `rendered/`.

`tools/manual_gear_diagnostics.py` reuses the established HSFZ framing/identity transport. It defaults to printing an offline plan. A separately authorized capture is fixed to DME12, first pins F101, then reads system name, raw4150, raw5881 and up to20 samples of5940. It has an absolute20second network-loop limit, bounded responses, one outstanding request per connection and no DID/address sweep. It stops repeated5940 reads on unsupported response or transport failure. No sessions, unlocks, resets, adaptations or writes are implemented. Exclusive output directories, ordered TX/RX bytes, monotonic/UTC times, held-position labels and hashed evidence survive identity failure.

Eight Python test groups pass: all byte states, malformed lengths/prefixes, fragmented/coalesced HSFZ records, wrong ECU/DID filtering, ACK/pending handling, negative responses, oversized/truncated records, record/deadline bounds, fixed read allowlist, default offline behavior, refusal to overwrite and identity failure. Socket-pair tests open no network interface. QNX target execution of a new reader is not claimed; the existing Mac-to-DME transport is prepared for observation.

Reproduce offline from the repository, with an existing private output directory:

```sh
python3 -m unittest discover -s tests -p test_manual_gear_diagnostics.py -v
c++ -std=c++11 -Wall -Wextra -Werror -fsanitize=address,undefined -Isrc \
  tests/test_manual_gear_candidate.cpp src/tach_bitmap.cpp -o "$PRIVATE_OUT/manual-gear-test"
mkdir "$PRIVATE_OUT/rendered"
"$PRIVATE_OUT/manual-gear-test" "$PRIVATE_OUT/rendered"
python3 tools/render_manual_gear_candidate.py "$PRIVATE_OUT/rendered"
python3 tools/manual_gear_diagnostics.py
python3 tools/manual_gear_diagnostics.py --decode 62594081
```

## Native receiver diagnostic investigation

Before finding the DME source, the retained008 FP was executed through static initialization and its real diagnostic registration table:104 rows at1D894. The read parser10F9510, validation/class dispatch10F4FE0, default-class entry10F71EA, request setter1031AAE, application callback10ED0DE and completion102CA9E/10F7452 execute in an isolated fixture. OS critical sections/SetEvent are inert and the application callback is separately invoked. This does not establish an automatically scheduled end-to-end network request. Development assertions are preserved; MMIO is a disclosed zero-filled model.

The full16-bit **application selector** was enumerated offline, yielding80 explicitly selected DIDs across75 branch entries, plus the4101–4164 range and generic fallthrough. This enumeration is not65,536 executed diagnostic services, and nothing was scanned on a vehicle. Of80 selected read executions,73 finish within the fixture; seven stop at unmodeled memory/session/assertion boundaries (401D,2521,401C,6F03,4013,4014,4015). No watched gear-cache access occurred in the executed prefixes. This is bounded branch evidence, not a proof that every conditional handler or receiver diagnostic route lacks gear.

The promising nearby4020 path is now decisively excluded:10ED9C6→102CDCC→10D2D34 returns constant01F4. Six different gear-cache values applied through the original setter1026772 leave that result unchanged, with no gear-cache reads. D031/5940/5881 in this **receiver** fixture return NRC31; receiver4150 returns a separate all-FF record. These results cannot be transposed onto DME12. Internal staged completion records are not presented as captured UDS wire replies.

The forwarding path10F539C→10F5658→105FB66 leads to GP13DCF2→13E7EE→3B1068. That application's explicit read switch has172A and1800–1803, routed to network/device queries or a fixed value. Its static leaf trace contains no new manual-gear read. No runtime execution of the hardware query functions is claimed. The native SID23 handler10F79AC is a negative31 placeholder in the inspected branches; no memory-read access was attempted or manufactured.

`tools/verify_manual_gear_diagnostics_008.py --fp ORIGINAL_008_FP --output NEW_REPORT.json` reproduces pinned initialization, registration count, five selected read controls and six constant-value controls. FP SHA256 remains `1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8`. Private scripts preserve the broader selector audit, seven failures, disassembly and the initially misaligned disassembly attempt. The early native investigation is retained as evidence rather than relabeled successful gear acquisition.

## Exact remaining observation and integration

The next useful car action is a small, separately authorized **read of this specific engine sensor**, with the car parked. Use the already verified connection and ordinary navigation yield to avoid competing with the installed boost poller. First compare held neutral, reverse and first against the actual cluster indication. If5940 is unsupported, malformed or unchanged, stop; inspect the retained4150 response against a matching schema before any further request. Do not enable mapping from an ACK or an all-zero result. If those distinct positions agree, record2–6 plus return to neutral and invalid/stale recovery. Movement and RPM/speed inference are unnecessary.

Prepared command (not executed):

```sh
python3 tools/manual_gear_diagnostics.py --execute \
  --gateway "$VERIFIED_GATEWAY_IP" --source-ip "$VERIFIED_MAC_IP" \
  --interface "$VERIFIED_ENET_INTERFACE" --held-label "$OBSERVED_CLUSTER_GEAR" \
  --samples 10 --output "$NEW_PRIVATE_CAPTURE"
```

If the sensor is verified, the integration path is DME12 read5940 over the existing diagnostic transport → strict candidate decoder → fresh Sample → existing V2 gear slot. Add polling to the existing asynchronous diagnostic owner, measure its effect on pressure/RPM timing, preserve error logging and factory arbitration, and enable only the observed mapping. This turn does not add a second production poller or replace the installed worker. A diagnostic definition and synthetic rendering cannot establish the missing original engine reply.
