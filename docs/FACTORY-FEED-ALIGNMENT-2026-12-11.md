# Factory feed alignment without sacrificing response time — 11 December 2026

The factory comparison is useful for reducing unnecessary work, tracking data
validity and renewing notification requests. It is not authority to replace the
faster RPM feed with a slower notification stream. **The current 10 ms RPM polling
path and 300 ms stale-input suppression remain unchanged in the target candidate.**

This isolated branch builds on `bc66364`, the completed factory investigation,
above `126935dd1c75e755bab3139567d464f91f2bb49d`. Installed internal2.4.4,
public2.1.1, the prepared2.4.5 kit, settings, permanent startup, firmware and V4
are untouched. All128 entries in the prepared kit's manifests still match.
No pickup-incident logs were collected; its cause remains unproven.

## Implemented application improvements

- Startup and subsequent view changes propagate effective HP/TQ demand into the
  factory feed. Ramp and all minimal views stop optional sport Gets, regardless
  of the user's hidden five-field profile. Saved preferences are not rewritten.
- Units, scales and percentages each track one logical pending Get. One optional
  send is selected per polling turn so RPM is reconsidered between optional sends.
  Status/error releases matching ownership; wrong-source messages do not.
  A demand change, elapsed timer or uncertain send result does not cancel it.
  An unsolicited matching Status remains indistinguishable from a reply: this
  is not proof of one outstanding physical request under every delivery pattern.
- Missing sport replies now have explicit clean recovery. While the property is
  selected, a stuck Get triggers the normal cleanup/exit path after3 seconds.
  The existing matched supervisor resumes only after verified cleanup and factory
  admission, using its250 ms cooldown. Subsequent optional-outage waits reuse
  the existing10/30/60-second policy, keeping valid RPM visible during those waits.
  A hidden sport property does not force a restart. Late valid Status can still
  drain ownership. Unknown cleanup still quarantines instead of restarting.
- The critical journal identifies a stalled sport function and its wait budget.
  This uses the existing optional-recovery counter; the event's exact reason
  distinguishes sport-property loss from diagnostic transaction loss.

This requires a **matched worker/supervisor pair** because the supervisor must
recognize `sport_transport:reply stuck`. These separate artifacts are not inserted
into the prepared installation kit. Boost, manual gear and selected extra
diagnostics keep their single owner, source validation, receipt provenance and
existing request/reply recovery.

## Notification-first prototype and its explicit boundary

The actual `Feed`, decoders, cache, worker, renderer and cleanup run with an
offline-only notification adapter. It observes communication health and local
provider generations, requests a property on activation, caches incoming Status,
and renews invalid/stale observed properties. Healthy cache reads never change
timestamps; equal values advance receipt time only when a Status actually arrives.
Unobserved properties stop local renewals; no unsupported Unsubscribe is invented.

`researchRequestPropertyNotification` and `researchNativePropertyOwnerReady`
are deliberately test-provided boundaries. They do **not** implement the native
serializer, prove ordinary-client admission, equate DSI readiness with the native
property owner's state, or establish target callback independence. The250 ms
renewal interval is an explicit fixture policy, not a decoded native timer unit.
Local generation changes cannot disambiguate late same-address Status after a
provider returns; the negative control preserves that limitation.

`SUPRA_FACTORY_NOTIFICATION_RESEARCH` requires both an offline test build and
fast RPM support. A non-test compilation is rejected. Neither QNX artifact
contains the research notification implementation. Normal target acquisition is
not silently switched to this prototype.

## Measured results and limits

All numbers below are host fixtures, not ECU sampling age or windshield latency.

|650 ms optional-send experiment | Maximum observed cached-RPM receipt age |
|---|---:|
|Original shared-polling baseline, reexecuted before changes |658 ms |
|Revised demand/bounded polling, optional values selected |657 ms |
|Research fixture, independent10 ms notification delivery |9 ms |
|Research fixture, independent100 ms notification delivery |99 ms |

**Demand reduction does not isolate a native send already blocked.** The baseline
and revised polling controls preserve that failure. The notification results show
the benefit only if incoming callbacks progress independently; native transport
execution must establish that premise before adoption.

The actual worker completed the modeled650 ms stall with158 frames and a12 ms
maximum consumed receipt gap on the10 ms stream. The100 ms stream produced21
frames and a100 ms maximum gap: acceptable for this fixture's freshness guard,
but not evidence of meeting the25 ms / no-spikes-over50 ms response target.
Source silence expired at300 ms and cleaned up; a new process drew again.
Hidden-sport and switch-away/back cases retained15/17 ms maximum consumed RPM
receipt gaps, with no sport Gets during the qualified hidden interval.

Eight focused test executables and20 actual host-process scenarios passed:

- Burst, unchanged-value, cached-read, silence, malformed/wrong-source, provider
  loss/return, rejected logical subscription, late-Status ambiguity and detach.
- All eight view demand scopes; pending ownership across deselect/reselect;
  preserved decoding, fast-RPM waits, diagnostic ownership and exit classification.
- Six full-worker notification/polling cases, two factory-yield/STOP cases, four
  existing RPM recovery controls, six sport recovery cases, and two diagnostic
  regressions. Persistent sport loss retained RPM progress during the longer wait;
  factory priority, explicit STOP and uncertain-cleanup quarantine passed.

These are modeled DSI/provider and loopback-renderer tests, not native receiver
screenshots, QNX runtime qualification or road endurance. All runs are serial.
Failed attempts remain private: a test identifier collision, omitted build flags,
read-only SDK object-output location, inappropriate Ramp upload-count expectation,
mixed Python/native clock origins, and an invalid Wave selector0 in the harness.
The final run uses selector1, the same `CLOCK_MONOTONIC` for cross-language event
comparisons, and positive RPM activity checks to prevent an empty-window pass.

## Target artifacts and reproducibility

GCC4.4.2 / QNX6.5, `gcc_ntoarmv7le_gpp`, C++98, optimized build. Both are32-bit
little-endian ARM dynamic executables with `/usr/lib/ldqnx.so.2`; dependencies
`libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, `libc.so.3` resolve by name, with
no unresolved strong imports against the retained runtime. This is static
validation, not target execution or proof of exact installed library identity.

|Artifact | SHA-256 |
|---|---|
|Worker |`b6222fc74e20f421af38a6c1db3a67c546e20a32627198fb9a6b91ad58b3f504` |
|Supervisor |`ced9008521bb78cacb997c5b2db2c88ad8009ec49d49fc772e46dd10d0f65a11` |

```text
python3 tools/run_factory_feed_alignment.py --profile PRIVATE_ACCEPTED_PROFILE --output NEW_PRIVATE_DIRECTORY
```

The runner refuses existing output, retains commands/stdout/stderr and failures,
pins source/profile hashes, and verifies its output manifest. The separate
`environment/build-factory-feed-candidate.sh` builds only the matched pair in
the licensed isolated SDK. Use a writable disposable source copy because QNX's
driver emits intermediate objects beside source paths. Keep source inputs
read-only on the host. No SDK, library, profile or private log bytes enter Git.

## Promotion gates and next concrete qualification

Prioritize RPM/tach/shift, then boost/manual gear; optional/slower fields must not
delay them. Keep the present fast path until measured acquisition/receipt age,
worst-case response, factory priority and clean recovery are at least as good.
Never trade a stable but slow display for an inaccurate shift cue or extend the
age of cached data to make it appear healthy.

The native step remains the recovered property notification builder: establish
its exact serialization and accepted ordinary-client routing, including any sport
activation requirement, then measure actual notification cadence and callback
progress during optional sends. Reuse the completed native lifecycle evidence;
do not infer acceptance from this test hook. Native send isolation remains open;
changing the outer `send()` integer is still not a proven deadline.

The existing logs-first visit and matched2.4.5 kit remain selected. This branch
is offline engineering, not a release, deployment approval or diagnosis of the
5:05–5:25 p.m. pickup freeze.

[Sanitized measurements](evidence/factory-feed-alignment-20261211.json) ·
[Original factory comparison](FACTORY-TELEMETRY-PATTERNS-2026-12-11.md)

Private recovery is verified: the8,467,201-byte owner-only Drive archive was downloaded, its SHA-256 matched, and all1,116 manifest members passed readback. The archive preserves engineering commit `c6be5185e60e4008e3cfa937bd5f3fc9de8c2a2e`, failed attempts and exact artifacts. [Recovery receipt](evidence/factory-feed-alignment-recovery-20261211.json).
