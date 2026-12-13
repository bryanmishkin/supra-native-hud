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
field are retained in model-build18. Run24 is the separate paired execution;
its result is not asserted in this checkpoint.

## Visible progress requirement

Once-per-second screenshots can alias the deliberately one-second RPM fixture.
The strengthened harness samples the custom cluster region at a different period
and rejects unchanged pixels beyond five seconds while that fixture alternates.
It also rejects disappearance before the guard itself requests withdrawal.
Three host controls establish changing input, frozen pixels despite continued
input and refusal to overwrite evidence. This five-second qualification bound
is not a production RPM-freshness policy or physical latency guarantee. Earlier
run23 did not execute this new detector; its exact copied harness is retained.

Next: complete run24, retain its actual outcome, and continue only from supported
remaining model/lifecycle evidence. Do not release the package on a passing hold,
positive ACK, successful compile or one clean guard alone. No vehicle action is
authorized by this work.

[Sanitized execution receipt](evidence/dual-spi-startup-20261212.json)
