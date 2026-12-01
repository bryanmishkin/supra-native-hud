# Custom package to larger-surface image provider — 30 November 2026

The car is disconnected. V1 was restored and verified before disconnection; this work changes no V1 source, installed file, startup entry or vehicle state. The [completed live cases](HUD-DIAGNOSTIC-SURFACE-LIVE-2026-11-30.md) establish that the factory larger windshield surface works. They do not establish custom-image access.

## New executable result

`tools/verify_hud_asset_package.py` constructs two original 408×132 RGBA packages and executes hash-pinned receiver004 code. It now proves a longer internal path than the earlier synthetic brush/cache tests:

1. Native memory-stream construction at `2f8ee8`.
2. Native owner-checked registration at `2e43c8`, including package allocation/parser `312edc → 313078`. Native validation flags are **zero**; no validation function is stubbed or instruction patched. The synthetic package has empty metadata, so this is not validation of an OEM package or installed firmware acceptance.
3. Native registered-package resolution at `2e42e0`, name search at `31394c`, and native zlib decompression at `17e190`. All 215424 pixel bytes and the 36-byte bitmap header match the generated input exactly.
4. Duplicate-name priority: registering B after A still resolves A. Removing A resolves B. Removing B returns no match. Wrong-owner registration and removal leave the package count unchanged.
5. A separate final probe executes the actual DefaultAssetProvider getter `2e85b4` through its cache miss and stops at bitmap constructor `2ebc50`. The constructor argument contains the exact custom decoded payload. No bitmap is inserted into the provider's name cache by the harness.

The emulator supplies bounded allocation, non-reusing frees, TLS and mutex operations. It intercepts downstream UI notifications (`2e9bc4`, `2eacc4`) because those consumers are not instantiated. Registration, owner checks, stream reads, package parsing, name resolution and decompression execute natively. The final provider probe stops before bitmap/GPU construction and does not claim provider-cache cleanup or drawing.

The generated `.ce51` files are **offline fixtures, not vehicle upload payloads**. They contain original synthetic pixels and a unique name. They are not firmware images and must not be sent as RIC bitmap packets or diagnostic routine arguments.

## Where registration comes from

New static tracing connects the loader to the provider:

| Path | What the code does |
| --- | --- |
| `2b5e04` | Selects an entry in the asset list by type; type1 uses `1b2030`, types2/3 use `1b2014`, type4 uses `1b1ff8`. |
| `1b2030 → 1abca0 → 2f8ee8` | Wraps a memory address in a stream object. It does not accept a numeric RIC image identifier. |
| `1abca0 → 2df8ec → 2e43c8` | Registers that stream against its owning asset manager. |
| `2e43c8 → 312edc → 313078` | Parses the asset package before appending it to the registered package array. |
| `2f7f78 → 2e42e0 → 31394c` | A named-provider cache miss searches registered packages in order. It does not call the numeric uploaded-image cache here. |
| `182518 → 17caf4`, then `17ce1e → 193a84/193a86` | Startup produces a two-entry asset list. The first entry is a computed memory address with type1; the second is an existing object pointer with type4. |
| `193ad4 → 190cd6` | Publishes internal asset-list pointers/types/count through state IDs127/128/129/12a. `2b5b40` consumes the list through `190cde`. These are internal state IDs, not established wire command IDs. |

The “RAM Asset” lead therefore has a concrete internal interpretation: a memory-backed package stream, including startup-mapped resources. The inspected startup caller does not convert a RIC bitmap upload into this stream. The direct-call scan is candidate discovery, not a complete proof that no indirect or alternate caller exists.

## Consequence for the next car test

Two independent connections still need proof before a custom-image car command can be prepared:

- **Transport/lifetime:** an externally reachable operation must register an owned package or bind an uploaded numeric resource, with an exact inverse and a known lifetime. An internal ARM function address or pointer is not an Ethernet command.
- **Selection:** the full-surface widget must select that owned resource. A102 selects fixed factory names. Adding an arbitrary new name gives A102 no new selector. Appending the same name also does not replace an earlier factory package, as the new native priority test demonstrates.

There is **no newly admitted car command in this checkpoint**. The three completed factory cases stay completed; no repeat strip, Hz or factory-pattern trip is scheduled. The next useful positive test is a bounded custom A/B image swap on the larger surface, followed by withdrawal and V1 restoration, but its external binding and cleanup must first be implemented and verified. Do not describe the offline fixtures as a ready car test.

Continue with the indirect callers and interfaces of the asset-list publisher/registration wrapper, or a direct full-surface resource binding. If an external route is found, confirm installed008 compatibility rather than reusing004 addresses. Preserve factory packages and V1; do not flash, overwrite assets, or remove factory packages to force name priority.

## Reproduction

Requires Python with Unicorn and the private receiver004 main image with SHA-256 `50130235f52573cc9facda89795486387ac4eb73a999026983694fd91d379761`:

```sh
python tools/verify_hud_asset_package.py --image /absolute/private/5ffc-49800000.bin --output /absolute/private/package-proof
```

The tool emits both original packages, raw RGBA buffers and `native-package-report.json`. The private checkpoint includes the exact firmware dependency, script, static traces and report. The firmware and generated package files remain outside Git. This work does not claim all possible research areas are exhausted.

## Saved checkpoint

Source/proof commit: `2900f576838adbddc71e2393aa8b0c3230bdc4a6` on `v2-ux`. [Private reproducible archive on Drive](https://drive.google.com/file/d/1L2smt9CbANu39ziCkXCDovBYdNpU0DiU/view): 4806646 bytes, SHA-256 `3c24e686a222e161e935d12eb4a12a56f3afdfb47675e4d48017fd1cee09c7cc`. All33 archived file hashes were checked locally; Drive metadata readback confirmed the ID/name/size. The archive contains the source at that commit; this receipt was added afterward.

## Exact008 resource-format admission audit

`tools/verify_ric_resource_admission_008.py` now executes the unmodified008
application predicates and unsupported-upload rejection path. The main-image
hash is pinned to `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`.
For each predicate it tests all256 byte values and three wider boundary values.

| Native application | Vtable / type predicate | Accepted resource types |
| --- | --- | --- |
| GuidanceApplication (B006) | `619cc0` / `2bb14d` | 1,2,3,7 |
| ListApplication (B00E) | `61a32c` / `2bbd19` | 1,3,7,10 |

The shared upload-union reader has12 branches. Presence of those readers does
not establish that either application admits the corresponding resource type.
In particular SVG type0, composite bitmap type9 and HgBitmap type11 fail both
application predicates. ListApplication also rejects PiP type2.

For every unsupported type in0..11, the verifier invokes the actual service
upload handler `1a9be3` with synthetic connected service/application objects.
All16 cases return `0x28`; neither payload-loader `2bc4a6` nor commit `2b9f88`
is entered. Only logging is intercepted in these handler cases. Predicates
execute without interceptions. Initial fixture development required supplying
the application's logging-context pointer; the resulting report includes that
synthetic context, not a booted application or a network session.

This closes changing the RIC upload format as a route to the named full-area
asset provider for these two applications. It does not prove all external
interfaces exhausted. The next useful binding evidence must come from a
supported bitmap/text consumer or the accepted Guidance PiP route, and must
show full-area selection through external messages. The morning factory
pattern and internal package-loader results remain separate evidence; neither
is promoted to a working custom performance HUD or ready car test.

Reproduce with the analysis Python environment (Unicorn and Pillow installed):

```sh
python tools/verify_ric_resource_admission_008.py --image /absolute/private/5ffc-49800000.bin --output /absolute/private/native-admission-report.json
```

V1, startup files, receiver firmware and the disconnected vehicle are unchanged.
