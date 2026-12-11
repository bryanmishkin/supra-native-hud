# Optional sending isolated from RPM — 11 December 2026

**An offline candidate now confines all optional metric sends to a separate helper process.** RPM keeps its own client, poll thread, native send lock, callback cache and 10 ms minimum request spacing. The helper owns HP/TQ units/scales/percentages and the existing single diagnostic owner for boost, manual gear and selected extra fields. Blocking any tested optional native-send boundary no longer stalls the worker's RPM requests or withdraws its display.

Installed/public **2.2 remains internal 2.4.6-rpm-display**, unchanged. This is a private candidate, not an installer, release replacement or target-execution result. Menus, settings, permanent startup, firmware, V4 and the existing installation/rollback kit are untouched.

## Baseline and reused work

Base is the released-workspace checkpoint `987c80b`; the current fresh-cache and qualified late-display-read fixes remain in the candidate. Source imports reuse the diagnostic helper/process tests from `6732812` and the bounded sport-demand tracker from factory-feed alignment `c6be5185e60e4008e3cfa937bd5f3fc9de8c2a2e`. The latter's notification research is **not** imported.

The [factory comparison](https://github.com/bryanmishkin/supra-native-hud/blob/c6be5185e60e4008e3cfa937bd5f3fc9de8c2a2e/docs/FACTORY-TELEMETRY-PATTERNS-2026-12-11.md) established that separate polling schedules still shared one native sender. This work reproduces the failure in the actual current worker: separately blocking units, scales, percentages or diagnostics causes the unisolated control to exit for stale RPM. A second thread behind that same native lock would not resolve it. Changing the outer native send integer is not a proven IPC/TCP deadline.

The factory lessons applied here are demand-controlled optional work, cached validated values, and bounded outstanding property requests. The established fast RPM polling/callback path, receipt timestamps, 300 ms freshness guard, and first-on flash behavior stay intact. No unqualified 100 ms notification stream replaces fast RPM.

## Implemented boundary

| HUD process | Optional helper |
| --- | --- |
| Own DSI client; only EngineSpeed2 Gets | Own DSI client; sport Gets plus the single existing diagnostic owner |
| Own native send lock and callbacks | Separate address space, poll thread and native lock |
| Fast RPM and shift decision; display ownership | No RPM requests and no display ownership |
| Reads at most eight nonblocking local datagrams per pass | Publishes optional cached snapshots every 20 ms; drops a full-channel publication |
| Expires helper publications after 250 ms | Preserves original observation times and diagnostic transport generation |

The existing compile-time name `SUPRA_DIAGNOSTIC_ISOLATION` is retained for compatibility with the earlier helper work, but now selects **all optional native-send isolation**. Ordinary release/default build scripts do not enable it. Packet version 2 adds HP/TQ values, units, validity and their original receipt timestamp. This is a private same-executable socketpair format, not a new vehicle protocol.

Sport demand follows the effective view and selected fields. Wave/Converge/Orbit request sport values only if HP or TQ is selected; Ramp and the four minimal views do not. Preferences are read at the existing 100 ms cadence. Hiding a field resets its visible sport cache but does not cancel an unanswered Get. One tracked logical request per property remains pending until a matching Status/error or an existing client-lifecycle reset. MOST Status has no nonce; matching unsolicited Status can release pending. Do not describe this as a guaranteed count of physical requests inside the factory service.

The helper's callback path drains a late matching property reply even after demand is hidden. Invalid payloads do not grant validity. A failed send conservatively retains pending ownership. Diagnostic timeout/provider-loss and late-final-reply ownership rules are retained; no competing diagnostic connection or Ethernet fallback is created.

The main process does not join a blocked native send. Helper control and parent-liveness monitoring use an independent thread; STOP allows 100 ms cooperative exit, then targets only the owned unreaped child and allows 200 ms for reaping. Graphics cleanup is still attempted; an unreaped helper cannot produce a successful cleanup result. The child closes inherited experiment/display descriptors before executing the same worker in helper mode.

**Failure tradeoff:** a blocked helper can make all its optional readings unavailable. RPM/shift remains independent locally. No automatic helper respawn was added after death, freeze or a permanently lost diagnostic reply: there is no established native cancellation/drain witness for that owner. Valid late replies may drain and recover during the existing lifetime. This is not complete diagnostic self-recovery.

## Executed offline evidence

The production C++ feed, worker, renderer and ownership logic run in actual host processes, against a disclosed DSI fixture and a loopback display peer. The fixture assigns different client addresses and models independent per-client service progress. It is not the real native DSI server or a complete head-unit boot.

| Check | Result |
| --- | --- |
| Same-source unisolated controls: blocked units, scales, percentage and diagnostic send | All four reproduced stale-RPM withdrawal; cleanup remained verified |
| Isolated units/scales/percentage/diagnostic blocks, steady and flash | RPM and selected pixels continued; no missed cue or delayed first-on flash |
| Correlated candidate RPM pixels and shift crossings | 2,870 frame selections, 53 complete threshold-crossing windows; 40 windows during blocked-send cases |
| Maximum modeled threshold crossing → selected shift pixels | **20.871 ms**, no observed spike over 50 ms |
| Maximum modeled RPM source age at selection | **21.161 ms** |
| Maximum candidate RPM reply gap | **17 ms** |
| Unblocked same-source controls | Maximum steady/flash crossing 19.585/20.534 ms; isolated 18.137/12.973 ms in the corresponding finite runs |
| All eight view scopes; HP/TQ deselection/reselection | Hidden optional sport traffic zero; valid sport values returned when selected |
| Unanswered sport replies across field deselect/reselect | At most one tracked Get per property; no demand-toggle reset |
| Helper role/admission/source checks | Main rejected optional start; helper ignored RPM; registration refusal, wrong-source/malformed values, detach and late hidden reply exercised |
| Snapshot codec | Original timestamps/source pairing retained; 22 malformed/future/stale cases rejected |
| Existing diagnostic process cases | 15 passed, including lost/late/uncertain replies, blocked send, provider loss, helper crash/freeze, view switch, handoff, STOP, parent death, genuine RPM loss and uncertain cleanup |
| Existing fast-RPM/diagnostic/async-journal controls | Passed |
| Installed fresh-cache correction | All 11 literal-production-function cases passed |
| Installed display recovery | Six actual-worker interleavings passed with helper enabled; lost/malformed/ambiguous cases still cannot claim cleanup |

The shift measurements decode selected RPM digits from actual uploaded pixels and correlate each with the production journal's source receipt and fixture source clock. Complete ON windows include misses; flash mode must begin ON. The benchmark is not an optical windshield measurement, an ECU acquisition clock, an endurance guarantee, or proof that a shared OEM service cannot stall both clients. The local 25 ms / 50 ms target passed in these finite cases.

Failed attempts are retained: a baseline compile caught an accidental extra argument outside the isolation build; one test changed to a non-Wave layout while retaining a Wave-only pixel oracle and was corrected to toggle fields instead; the initial static audit used a Python environment without pyelftools, then passed using the retained analysis environment. No production check was disabled to make them pass.

## QNX artifact

The retained licensed SDK compiled only the candidate worker, in a network-disabled isolated build container, with GCC 4.4.2, `gcc_ntoarmv7le_gpp`, C++98, optimization, warnings as errors, factory diagnostics, fast RPM at 10 ms and isolation enabled. No supervisor/menu/release package was rebuilt.

Worker SHA-256: `aaebb74520324b37d2e915d42d0a8bc0e87f53d3ca9ae636f4aa0247524ae250`.

The ARM32 little-endian executable, interpreter, dependency names and strong imported symbols pass the existing static audit against retained head-unit libraries. Readelf output and exact commands are private. Native QNX execution, dynamic DSI stack loading, fork/exec/reaping behavior and both clients' admission remain unverified. Compilation is not a target load check.

## Remaining qualification

1. Establish actual native admission of the helper plus RPM client, including their overlapping Vehicle05 controller registration, assigned addresses and correct reply routing. Fixture acceptance does not establish it.
2. Verify RPM progress through the real factory service while an optional client send is delayed. Process isolation removes our shared mutex/thread; it cannot promise independence inside a shared server/provider, OS scheduler or IPC implementation.
3. Qualify target helper execution, bounded local snapshots, cleanup and the existing journal workflow. Keep helper restart disabled until late-response/owner-death attribution is established.
4. Only after native coexistence qualification, prepare a matched upgrade/rollback against the then-installed pair. No new car procedure, connection, install or default build change is part of this result.

The existing receiver emulator does not supply the complete native head-unit MOST provider. Extending sender fixtures alone cannot close these native-service gates. This candidate resolves the demonstrated application-level coupling; it does not identify the missing upstream ECU age or prove the pickup incident was caused by optional sends.

## Reproduction and preservation

From this checkout, run `python3 tools/check_optional_send_isolation.py --profile PRIVATE_PROFILE --reference PRIVATE_RPM_REFERENCE --out NEW_PRIVATE_OUTPUT`. It uses the retained 230×36 RPM reference frames, runs loopback fixtures serially, refuses existing output, and records commands, raw results and source/input hashes. The component commands were executed for the results above; the consolidated runner exposes the same sequence for a new run. Target recipe: `environment/build-diagnostic-isolation-candidate.sh` in the retained SDK.

[Sanitized case results and identities](evidence/optional-send-isolation-20261211.json) accompany the source. Private raw logs, failed controls, target/host binaries, source snapshots, hashes and recovery bundle are kept through the existing verified Drive readback workflow. Original inputs and the installed-release kit remain unchanged.

### Recovery verification

Engineering commit `0fd5709265628f76e4b941759bdfc8ee9c634e99` is pushed on `feature/rpm-send-isolation-20261211`. The owner-only Drive archive was downloaded again: all 523 manifest members and the 3,136,727-byte archive matched. Archive SHA-256: `a3f80d0d3a67724471936b1647acefa90950262197c74218bbff71653212a17c`. The private archive includes the incremental Git bundle, changed-source snapshot, original test inputs, failed controls, raw test evidence and target artifact. Seventeen baseline/candidate files in the existing installation kit verified unchanged. The original `v2-ux` checkout remains at `987c80b`, including its unrelated unpublished menu-tool directory.

### Native follow-up and review kit

The subsequent [native two-client verification](NATIVE-OPTIONAL-CLIENTS-2026-12-11.md) closes decoded service constructor/registration/owner/reply compatibility for the retained inputs. Twelve native-derived queue copies passed production callbacks; an exact 2.2 rollback and upgrade review kit passed 38 interrupted transactions. Full native DSI startup, shared-service progress and QNX helper lifecycle remain unqualified. The historical limitations above describe this report's original run; the follow-up does not turn host timing into vehicle timing or permit deployment/respawn.
