# Recovery from an unanswered metric request — 10 December 2026

The new car logs identify an application recovery gap: one sent diagnostic request can time out without a final reply, leaving boost, gear and selected extra metrics unavailable indefinitely while RPM continues. Normal navigation handoff/new worker restored fresh readings. This report covers the subsequent offline correction, not a second vehicle installation. The original reason the factory reply disappeared remains unknown.

## Implemented behavior

The worker now observes the existing diagnostic owner's state and exact dispatched-request identity. If selected readings still need that route and the same request remains abandoned for3 seconds, it rechecks the state and follows the ordinary HUD cleanup/exit path. A final late reply draining the request cancels the recovery decision. Selecting a mode that does not need diagnostics cancels it too. A missing provider with no dispatched request does not manufacture a recovery trigger.

The code does not clear the waiting state, discard its correlation guard, create a second diagnostic owner, switch to Ethernet, or issue a factory-service reset. Freshness limits and request validation remain unchanged. A poisoned dispatched transaction is also eligible after the bounded wait; no reconnect inside that poisoned generation is treated as a drain witness.

The matched supervisor recognizes only a valid, clean, previously drawing `diagnostic_transport:reply stuck` terminal result. It waits for the old process to exit, records evidence and applies a250ms cooldown. A new worker still requires factory admission, dashboard enable, and no STOP/fault. Uncertain cleanup quarantines instead of restarting.

For repeated diagnostic stalls, the new worker keeps RPM and its remaining valid graphics running while waiting10,30, then60 seconds before another recovery attempt. This avoids spending those longer waits with the whole HUD withdrawn. The brief cleanup/restart still withdraws the performance graphics; it is not seamless diagnostic-only reconnection. The counter caps at3 and resets after a worker lifetime of at least120 seconds before a new diagnostic-stall exit. That lifetime rule is not a claim of120 seconds of successful diagnostic traffic.

Exit records now retain diagnostic generation, dispatch time, state and abandoned/poisoned flags alongside the RPM snapshot. The supervisor journals each diagnostic recovery decision. The same native DSI transaction state machine and request allowlist remain in use.

## Offline validation

Eight cases passed using actual production feed, worker and supervisor host processes with disclosed modeled DSI callbacks and a loopback display receiver:

- Lost final reply: only one abandoned request in the old process; RPM continues; clean exit and new process restore fresh boost/gear.
- Extra-metric-only selection: the same recovery restores valid selected extra readings.
- Late replies: final replies drain normally without a recovery restart.
- Hidden diagnostics: selecting shift-only prevents an irrelevant restart.
- Factory activity during retry: no HUD restart until factory admission returns.
- STOP during retry: no restart and complete owned-resource cleanup.
- Persistent loss: the second worker keeps updating RPM during its10-second diagnostic wait; retries remain bounded.
- Failed cleanup: quarantine, retained resources/evidence and no new worker.

Five existing RPM regression cases also passed: lost reply, blocked native send, factory priority during retry, STOP, and uncertain cleanup. Native feed controls passed30 replies, late-reply isolation and reconnect poisoning. The focused policy checks cover request identity, late drain, unselected metrics, capped waits and strict terminal-result classification.

The first cleanup-failure fixture was wrong: it dropped a normal animation-removal acknowledgment before diagnostic recovery. That failed run is retained. The corrected fixture waits for cleanup withdrawal before dropping resource-removal acknowledgment. No production guard was relaxed. A first static-audit command used Python without pyelftools; the existing analysis environment completed the audit.

## Target artifacts and remaining qualification

Both binaries compiled with the retained licensed QNX6.5 SDK, GCC4.4.2 `gcc_ntoarmv7le_gpp`, C++98, warnings as errors. They are ARM32 little-endian executables using `/usr/lib/ldqnx.so.2`. Dependency and strong imported-symbol checks passed against retained target libraries; no missing libraries or unresolved strong imports were found.

| Offline artifact | SHA-256 |
|---|---|
|Worker|`1f79d5d164dd0755e6d238a155c6ec6c74aa14479bf4c19b4f88a89d8416c6de`|
|Supervisor|`12249170fc4dee37683d01040fccb6ea4011fdf5df4e5e71354ca594b9d8849c`|

These must be packaged as a **matched pair** against the current installed minimal/My Vehicle build. Menus, settings, permanent startup and the handoff library need no changes. The existing old-baseline kit must not be reused or have its pinned hashes edited to force this correction through.

Compilation/static imports and host fixtures do not establish execution on QNX, physical recovery time, ECU cancellation, cross-process physical reply delivery, or road endurance. The existing navigation recovery demonstrates that a new worker can regain useful data in this observed car session; it does not cover every delayed/reordered reply. A guarded target-loader check, exact upgrade/rollback rehearsal for the new baseline, and a short separately authorized vehicle acceptance remain before deployment. Source identities and case results: [evidence](evidence/diagnostic-recovery-20261210.json).

Private recovery is verified: original car records, exact installed kit/rollback, offline binaries, source, test failures and results, and the engineering bundle were backed up to owner-only Drive. Downloaded ordered parts reconstructed the exact archive; all3,034 manifested files passed size and SHA-256 checks. [Verification receipt](evidence/minimal-installed-recovery-backup-20261210.json).
