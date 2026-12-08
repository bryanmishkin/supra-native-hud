# Current-trip display dropout — owner observation

On8 December the owner reported: "Current car trip had at least one flash out of the entire thing, but it came back quickly."

This establishes at least one observed disappearance and quick return, with no measured duration or event timestamp. "Entire thing" has not been resolved into custom performance row versus the factory speed display too. The earlier report that only the performance row disappeared concerns a different observation and must not fill this gap. No manual recovery action was reported; the actual recovery mechanism is unknown.

The last verified installed version is public2.0.1/internal2.3.1. No fresh target identity, logs or capture were collected for this trip. The shared diagnostic recovery, tach-scale and configurable warning-band changes remain offline candidates. This observation is not evidence that those changes were running or failed.

While the next upgrade was being prepared, the owner supplied three further time references: **about4:50**, **5:18** and **5:19**, each describing the whole dashboard disappearing and returning. Preserve these as approximate owner-clock windows on the current trip; timezone/AM-PM and target clock correlation have not been independently established. They may overlap the earlier untimed report, so do not add that report as a fourth distinct event. The owner's word "crash" describes the visible symptom; no process exit has yet been established. Whether factory speed disappeared is still unconfirmed.

## Next authorized parked collection

Preserve all surviving current/previous journals, trip slots, supervisor/resident events, faults and process/heartbeat state before stop/restart or new testing. Use the existing read-only collector and record any access-related handoff separately. Do not initiate a new diagnostic poller to recreate the symptom during evidence preservation.

Correlate the original monotonic and wall-clock identities to distinguish:

1. Factory navigation/radio ownership withdrawal and return, including the recorded reason and transport state. A `factory_navigation_request` exit alone does not prove the owner deliberately activated navigation; earlier retained records also contain `factory transport closed` terminal events.
2. RPM freshness loss and subsequent return while the same worker remains alive.
3. Display transport/resource failure, cleanup and any supervisor-driven worker replacement, using PIDs, generation/startup identities and exit outcomes rather than visual recovery alone.
4. Pressure/gear availability immediately before and after the dropout. Keep source unavailability distinct from the whole display disappearing; this report does not establish their recovery.

Report incomplete windows and overwritten/unavailable logs explicitly. Deduplicate repeated snapshots, and do not count old retained faults as new trip incidents. No causal diagnosis, new vehicle access or code change is justified by this observation alone.
