# Paired startup, acknowledgments and the real deadline guard

The car-readiness goal remains active. One run now completes the actual embedded
120-second supervisor deadline and restores both complete displays. It then fails
a later native capture restart. **The complete candidate is not qualified for
installation.** Installed 2.2, its settings/permanent startup, original receiver
inputs and other worktrees are unchanged; all work is offline.

## Closed controls

| Run | Change and actual outcome |
| --- | --- |
| 19 | Separate SPI-completion queue model; 90-second hold passed, later native capture start failed. |
| 20 | Existing timer-configuration tracing; factory baseline never appeared. No custom drawing. |
| 21 | Reduced read-only lifecycle observer; factory baseline failed. Cluster remained at zero, HUD blank. |
| 22 | Normal GPIO level delivery, without the experimental pending-interrupt hold; factory baseline failed. |
| 23 | Same model and level delivery, but actual input delivery from reset instead of the inherited four-second input backlog. First sequence passed all 23 states and 991 posts. The actual embedded guard passed all nine states, 1,033 posts, and stopped cleanly at 120.148 seconds. The restarted hold ran 90.140 seconds/815 posts, then a later capture start failed. Total restarted-phase posts: 905; seven state snapshots. Zero native reset requests, one native capture-start failure. |
| 24 | Isolated SPI soft-reset correction. Factory baseline failed; custom drawing did not start. Zero native reset requests or capture-start failures. This correction is not adopted. |
| 25 | Original SPI register semantics with a bounded, read-only peripheral observer. Factory baseline failed. The observer caught an external one-byte transfer with controller EN=0; the model nevertheless put data in RX and set completion before initialization. Subsequent disabled configuration writes and empty-FIFO exchanges were also observed. |
| 26 | Narrow disabled-transfer correction with the same observer. Factory baseline failed; no custom drawing. The complete transfer records match in both directions, but only the initial one-byte exchange is present; no later acknowledgment exchange appears over the remaining 116.678 seconds of GP trace. |
| 27 | Same peripheral correction with the separately tested shared virtual-clock control and input delivery from reset. Factory baseline failed; no custom drawing. Neither clock coherence nor the disabled-transfer correction is a qualified fix. |

Run23 preserves the receiver application and native error checks. It demonstrates
a successful complete deadline stop in this boot, not reliable startup across
boots or recovery after the later failed capture. The guard consumed only its
private trial token, recorded an owned session, child exit zero, process group
gone, no forced termination and no permanent-enable change. Complete final HUD
and cluster pixel comparisons passed for that guarded phase. The target remains
unmodified; this executes the actual supervisor guard with host paths and the
existing disclosed Screen, telemetry and factory-event fixtures.

The preceding lifecycle analysis of run10 resolves nine unique source-off/clear/
drain/stop windows. Later windows lack a source-off write before the next control;
they must not be assigned an invented matching write. All 15 observed native
start results were zero, despite the eventual stale panel in that older run.

## Internal-link evidence

`audit_spi_trace.py` correlates transfer lengths in the two original emulator
logs, preserves acknowledgment bytes/padding and checks fixed four-transfer CRC
groups. It refuses incomplete lines and unmatched directions. It does not infer
a missing acknowledgment or claim a rejected group proves physical corruption.

| Run | Correlated transfers | Observed acknowledgment transfers | Last acknowledgment to end of GP trace |
| --- | --- | ---: | ---: |
| 20 | Both directions match | 1 (initial exchange) | 116.235 s |
| 21 | Both directions match | 187 | 113.448 s |
| 22 | Both directions match | 2,126 | 96.524 s |
| 23 | Both directions match | 15,078 | 53.443 s |

The failed startup recordings therefore show missing acknowledgment progress,
not merely a slow host PNG. They do not yet identify the initiating native
failure. Eight focused audit tests cover valid/corrupt groups, missing ACKs,
missing transfers, unexpected lengths/padding, truncated records and timestamp
regression.

## Separate, source-backed SPI correction

The retained generic QEMU `hw/ssi/imx_spi.c` implements EN=0 as a soft reset:
CONREG survives, other registers/FIFOs reset, and disabled register writes other
than CONREG are ignored. The paired model only cleared FIFO counts; it retained
interrupt enables and completion/overflow flags and accepted disabled writes.

An executed test of the generated model's actual register functions reproduces
that discrepancy: the old model retains an asserted IRQ after disable and accepts
the disabled writes. The optional correction clears that IRQ and state, preserves
CONREG, ignores disabled writes, then passes enabled TX/RX and write-one-to-clear
controls. Only IRQ/master boundaries are inert fixtures. No native receiver
instruction, assertion, return or ownership state changes.

`--spi-reset-contract` is an isolated peripheral option, not the cause claimed
for every failure or an adopted vehicle fix. The generated source, binary,
original-input hashes and a supplement recording the initially omitted option
field are retained in model-build18. Run24 failed the factory baseline. The
native initialization also writes configuration while disabled, so the generic
master-model contract cannot be treated as a qualified replacement for this
custom slave model.

## Disabled-transfer control

Run25 establishes a narrower model defect independently of that reset proposal:
an external transfer arrives while EN is zero, yet changes RX/completion state.
The isolated `--spi-disabled-transfer` control prevents those state changes while
preserving the existing zero idle-response bytes. It does not manufacture an ACK
or establish the physical voltage of an undriven MISO line. Executing the actual
generated exchange code verifies disabled state preservation, then enabled
one-byte and sixteen-byte exchanges, followed by another disabled exchange.

The read-only observer records pre-operation state, including transfers rejected
by this control. It is bounded to 10,000 records plus an explicit truncation marker.
Receiver instructions, return values, error checks and application state are
unchanged. Model20 combines this narrow control with observation; run26 tests it
through the existing factory-baseline and complete lifecycle gates. No causal
claim for the later capture restart follows from the isolated test alone.

The retained link wiring identifies FP serial0 as master and GP ECSPI5 channel0
as slave. CONREG's channel-selection field must not be confused with that physical
channel's master/slave bit. Configuration `0x07fce2e1` does not establish that the
receiver has incorrectly switched this physical link to master mode.

## Missing function-processor receive event

The retained FP model contains a separate, direct inconsistency. Its local SPI
device receive path appends real bytes to RX and sets `rxnew`. Its paired-processor
reply parser appends the received bytes but omits that event. With the existing
`MINIKSS_SPIDELAY=1` recipe, `spi_irq` requires `rxnew` as well as elapsed wire time,
the receive threshold and the interrupt enable. Bytes in RX alone cannot assert
the receive-ready interrupt under those conditions.

`test_link_receive_event.py` executes the actual retained `link_poll`,
`spi_finish`, `spi_irq` and register-access functions with inert QEMU timer/IRQ
boundaries. The old model receives the exact sixteen bytes but never raises the
receive event at its deadline. The isolated correction sets the event only when
the parser actually appends a received word. It preserves the existing deadline,
threshold and mask; there is no early IRQ. Actual clear-register and FIFO-read
paths then drain the event. A missing reply creates no event; a later one-byte
reply asserts it only after its own deadline; masking suppresses it.

The first test failed compilation because its fixture lacked the unrelated
EEPROM-address field; the second lacked the output stream needed by the existing
one-byte handshake. Both failures are retained. The corrected third test passes.
This proves a model inconsistency, not the cause of every retained receiver
failure or a vehicle defect. Model21 adds only this receive-event correction to
model20. The following paired runs retain native supervision and all
pixel/withdrawal requirements.

## Closed receive-event follow-up

| Run | Measured result |
| --- | --- |
| 28, no native observer | Factory baseline established; 90.078 s hold /827 posts. 265 pixel-progress samples, maximum observed unchanged span1.329 s. No SPI wait209 or native reset; later capture-start failure, seven completed states/890 total posts. |
| 29, reduced read-only native observer | Factory baseline established; 90.068 s hold /828 posts. 266 pixel-progress samples, maximum observed unchanged span1.013 s. One SPI wait209, no native reset; later capture-start failure, ten completed states/912 total posts. |

The observed spans are for the alternating test input, not production response
or source-to-photon latency. Neither passing hold qualifies the later lifecycle.

Run29's exact transfer counts match in both directions:62,381. It records12,002
one-byte master acknowledgments, then589 transfers over16.503 GP seconds without
another acknowledgment. The last valid exchange is followed by retransmissions;
the audit retains the actual bytes and does not manufacture an ACK. Missing
later application delivery cannot be repaired by declaring a posted frame ready.

The first native stop records an FP source-off write968.410 ms before the
activity-clear return and succeeds. Later stop windows have **no source-off
write**, not a measured negative delay. One such stop returns74 from activity
clear, then reports stop success; the next start returns59. This is a reproduced
failure after link progress stopped. It does not establish which processor's
native decision first lost progress or that physical hardware has this defect.

Run30 reuses the separately executed shared-clock control with model21's receive
fix. The older shared-clock run27 lacked that fix and never established the
factory baseline. This new control therefore addresses a changed prerequisite;
it does not retest an unchanged failed setup. No receiver instruction or
application success result is replaced. Its complete serial result remains
required before acceptance.

[Closed follow-up receipt](evidence/dual-receive-followup-20261212.json).

## Visible progress requirement

Once-per-second screenshots can alias the deliberately one-second RPM fixture.
The strengthened harness samples the custom cluster region at a different period
and rejects unchanged pixels beyond five seconds while that fixture alternates.
It also rejects disappearance before the guard itself requests withdrawal.
Three host controls establish changing input, frozen pixels despite continued
input and refusal to overwrite evidence. This five-second qualification bound
is not a production RPM-freshness policy or physical latency guarantee. Earlier
run23 did not execute this new detector; its exact copied harness is retained.

Next: complete run30, retain its actual outcome, and continue only from supported
remaining model/lifecycle evidence. Do not release the package on a passing hold,
positive ACK, successful compile or one clean guard alone. No vehicle action is
authorized by this work.

[Sanitized execution receipt](evidence/dual-spi-startup-20261212.json)

The source and closed run19–23 evidence are privately retained in the verified
[M22 archive](https://drive.google.com/file/d/13ZHLqeZbc__dNJfBT5F9vNVYieXBvuoC/view)
and [artifact index](https://drive.google.com/file/d/1NmnVUrIPd97ktE_7LKLqw6oCeObdtmUD/view).
The downloaded archive matched all 1,257 manifest entries, including the exact
source archive at `9a67ace46a44a0c4aed408ba2f6d8effbf7e2fbc`. Later experiments
are not covered by that checkpoint.

[M23 SPI implementation and closed runs24–27](https://drive.google.com/file/d/1mGIix64uBKSR1Xgfx7D4ufa6gQwgYu0I/view)
and its [23-archive index](https://drive.google.com/file/d/1CvIp8-PLV7W2oVArRvxRvPIBuUiZjhDI/view)
passed downloaded readback, all249 manifest entries and exact nested Git source
at`51203194030d27da3d8320a399b0e10190dfeff4`. Runs28 onward are later evidence.
[Readback receipt](evidence/dual-spi-receive-private-recovery-20261212.json).

## Complete serial success and failed fresh-boot repetition

Run30, using the receive-event correction with the shared virtual-clock control,
passed all three sequences without a native observation plugin:

| Phase | States / posts | Measured completion |
| --- | --- | --- |
| First sustained |23 /993 |90.030 s hold /829 posts; exact final displays |
| Actual normal-boot guard |9 /1,052 |120.112 s; no forced exit, owned group gone, cleanup recorded; exact final displays |
| Restarted sustained |23 /1,040 |90.088 s hold /814 posts; exact final displays |

The boot contains no native reset or capture-start failure. Its actual receiver
images and the failed predecessors are retained separately. Host telemetry,
Screen forwarding and factory-broker inputs remain fixtures. The shared clock
is an emulator change, not a physical clock-rate or optical-latency claim.

Run31 repeats that exact configuration from a new boot and **fails the factory
baseline**, without starting custom drawing. Its matched transfer logs contain
only the initial one-byte acknowledgment and no further ACK for152.026 GP seconds.
This prevents treating run30 as a reproducible startup repair. Run32 enables the
already unit-tested bounded ready-edge queue, now with the corrected RX event.
It remains an active qualification, not an approved deployment configuration.

The new stationary qualification checker requires two closed successful boots
with the same emulator configuration, the exact tested host application hashes,
both90-second holds, continuous pixel progress, actual120-second ownership
cleanup, and independently compared complete final displays. Failed retained
runs23/28/29 are refused. A single successful run does not enable the package.

The application/menu transaction gate now distinguishes a bounded stationary
trial from permanent activation. An intact, component-matched offline receipt
may enable only trial/recovery phases; it cannot enable permanent activation.
Five grouped gate tests pass, including every required-check omission, changed
components, missing/changed/symlinked receipts and unsupported claims. The
unqualified prototype package passes all12 offline CLI phases and110 interrupted
trial/rollback cases plus14 refusals. No target binaries were rebuilt or deployed.
The initial rehearsal used an incomplete baseline package and failed before the
transaction; its corrected run uses the complete retained horizontal baseline.

[M24 closed runs28/29 and shared-clock build](https://drive.google.com/file/d/1xiUCcnAYIIiBZNuRca_PcI8hmJxIXKBy/view)
and its [24-archive index](https://drive.google.com/file/d/1c65XTImdU8OeF6gPoUymUsImHyBbaiWi/view)
passed downloaded readback:649 manifest entries and exact nested source at
`861295e9b1a95139017883804c49fb30d8e41dc7`. Runs30 onward and the new package gates
postdate that archive. [Readback receipt](evidence/dual-receive-followup-private-recovery-20261212.json).

## Queued-edge replication

Run32 combines the corrected receive event, shared virtual clock and ordered
ready-edge queue. All55 states pass over3,109 posts. Its guard stops at120.116s;
all three complete HUD/cluster restorations match the original baseline. Both
90-second changing-input holds pass. No native reset or capture-start failure is
logged. This is a complete serial success with unchanged receiver inputs.

Run33 is a fresh boot with the same configuration. It fails before the factory
baseline and before custom drawing. Both directions contain4,434 corresponding
transfers;104 acknowledgments are followed by3,916 transfers over107.920GPseconds
without another acknowledgment. This repetition fails startup qualification.
The package remains blocked; run32 is not silently substituted for repeatability.

A bounded peripheral observer now records native FP external-interrupt setup,
ready-edge delivery and IRQ97 entry without changing receiver code or register
values. Its first trace exhausts the4096-record budget on unrelated periodic bit9
clears before the relevant setup. That failed observation is retained. A revised
observer retains every ready-bit clear and changed configuration write while
excluding repeated unrelated clears. This is diagnostic instrumentation, not a
peripheral-behavior correction or proof of physical firmware failure.

[Closed replication evidence](evidence/dual-queued-clock-replication-20261212.json)
· [M25 downloaded readback](evidence/dual-serial-trial-private-recovery-20261212.json).

## Native external-interrupt enable control

The filtered observation records the actual ready-bit activation: native code
clears pending bit28 via`B0620010`, then writes bit28 to`B0620004`. The model
keeps`B0620000` at zero. Native query routine`1058D8E` reads that latter register;
activation is`1058D68`, disable`1058D54`. The existing model also asserts external
interrupts from pending flags without an enable mask.

`test_fp_external_irq.py` executes those exact retained Thumb routines against
compiled, extracted MMIO blocks from the original and corrected models. Only
interrupt lock/unlock calls are inert. The old model returns0 after activation
and asserts the interrupt while disabled. The correction returns1 after enable
and0 after disable; a pending flag survives masking, enabling reasserts it, and
W1C releases it. It updates the native set/clear aliases and gates external IRQ
output on the resulting enable mask. It does not alter a receiver instruction,
force an acknowledgment or implement unqualified polarity/filter modes.

This is a reproducible model inconsistency. It does not establish the initiating
cause of every prior failure. Model24/shared-clock07 is its isolated paired
control, run34. The unchanged native application must still complete every
rendering/withdrawal assertion and a fresh repeat before trial qualification.

[Executed native/MMIO control](evidence/dual-fp-external-irq-20261212.json).

## Repeated native lifecycle qualification completed

The external-interrupt correction passes runs 34 and 35, two fresh boots using the same model24/shared-clock07 binary. Together they complete 110 states and 6,112 posts, four 90-second changing-image holds, two actual guard deadlines (120.075 / 120.068 seconds), factory handoffs and restart. All 12 complete HUD/cluster cleanup images match the original baseline. There are zero native capture-start, SPI-wait209 or supervision errors; no receiver patch, debugger or forced callback is used. Original inputs are unchanged.

`qualify_stationary.py` independently verifies both closed runs, exact application identities, identical model/configuration, visible progress, deadline/result ownership and pixel restoration. All nine checks pass. The resulting receipt qualifies only the bounded stationary-trial/recovery controller, not permanent activation or physical routing. Earlier successes without a passing repeat and all failed controls remain retained. [Current handoff](DUAL-NEXT-CAR-2026-12-12.md) · [Sanitized measurements](evidence/dual-repeated-stationary-20261212.json).
