# Combined native menu → HUD verification

Offline only. `run.py` connects the actual instrumented native menu callbacks to
the actual host-built V2.2 supervisor/worker and unchanged paired008 receiver.
It does not draw menu/HUD substitutes or invoke menu action callbacks directly.

The two emulated application environments do not share a filesystem.
`bridge.py` accepts only complete four-file observations printed by the native
rehearsal and mirrors their original small saved values into a private host
directory. The additional printed blank line establishes each saved newline.
Absent is distinct from invalid/incomplete; incomplete rounds are never applied.
The bridge does not read desired test values. This bridge is **not** installed in
the car, where menu and worker use the same persistent preference paths.

Telemetry is simulated:6500RPM, gear6 after the initial diagnostic sequence,
absolute200kPa/ambient100kPa (14.503774PSI), and the existing factory sport parser
fixture. Factory idle/admission observations use the existing supervisor test
broker. The real worker performs all image rendering, encoding, resource swaps
and withdrawal over a byte-preserving loopback relay into stock paired008.

The receiver-side relay owns its connection while workers are stopped. It saves
and consumes only complete idle transport-cookie records when there is no
worker; an unsolicited application response fails the test. Worker framing,
cookie bounds and acknowledgement validation remain unchanged. The first run's
undrained-cookie failure is retained, not treated as a passed restart.

Required private inputs: the pinned HMI runtime/profile/native input support,
instrumented sliderF package, production V2.2 host test binaries, exact private
profile, and stock paired008 images/QEMU from the earlier upgrade evidence.
No downloads, car access or physical-device commands are in the runner.
Head-unit runs share an inspector port, so run them serially. One head-unit
emulator and its paired receiver emulator run concurrently for this test.

```sh
python3 -m unittest discover -s tests -p 'test_v22_menu*.py' -v
python3 tools/v22_menu_hud/run.py --workspace /private/workspace \
  --evidence /private/combined-menu-run --hmi-run combined-b
python3 tools/v22_menu_hud/analyze.py /private/combined-menu-run --hmi-run combined-b
```

The private evidence directory must already contain the prepared isolated HMI
root/profile, `input.py`, `capture.py`, and its running named HMI instance. Start
the existing controller announcement helper for that instance. The runner
creates `combined/` exclusively and owns only its temporary host processes and
paired receiver. Stop the named HMI separately through its recorded QMP socket.
Never run two copies against the same loopback ports.

`analyze.py` requires complete230×36 pixel matches to prior actual uploads,
correlates the saved preference rounds, checks both flash phases and compares
the entire HUD and cluster for withdrawal. It uses a one-second settling window;
this is not an end-to-end latency benchmark. HMI and supervisor process restarts
are distinct from a complete physical head-unit reboot.

`production_menu.py` separately tests the exact uninstrumented five-file menu
package through the normal Media/Radio entry in a fresh disposable HMI copy.
It uses controller input and read-only scene/screenshot observation, with no
added XML focus events or direct settings action calls. Existing emulator
graphics/input/platform accommodations remain disclosed.

## V2.3 layouts and colors

Use `run.py --v23 --worker <V23 host worker> --supervisor <V23 host resident>` with the isolated V2.3 native HMI root. The combined observer source is `tools/v23_menu_rehearsal.cpp`, compiled with `SUPRA_V22_SETTINGS` and `SUPRA_V23_SETTINGS`. It is never an installable menu. Add only its initial focus event53 in the disposable rehearsal XML; preserve the separate exact production package.

`analyze_v23.py <evidence>` correlates complete six-file native observations with full230×36 uploads and displayed pixels, all layouts/colors, shift behavior, process restarts and full-display cleanup. `production_menu.py <isolated-production-root> --v23` checks normal Media entry, layout/color selection and Back/reopen using the exact uninstrumented package. Do not run paired receivers concurrently. Private manifests pin original inputs and all emulator accommodations; see the V2.3 report.

## Public2.1 (internal V24)

Use `--v24 --worker <host V24 worker> --supervisor <unchanged host resident>`.
Compile the same offline rehearsal source with all three settings flags,
including `SUPRA_V24_SETTINGS`, in a disposable HMI copy. Only the rehearsal
library and the existing extra native focus event53 differ from the separately
verified production menu package. Do not package the rehearsal library.

The seventh observed file is the canonical multi-line `display-profile-v21`.
`profile_bridge.py` validates its bounded hex record and waits for a complete
seven-file native observation before mirroring anything. Native callbacks
write the original file; the observer never supplies desired selections.
The harness sets only the host worker's private profile path. The preserved
production resident needs no new environment because the car already shares
the menu's canonical preference path.

`v24_steps.py` exercises all three layouts, Ice Blue, oil temperature and
voltage selections, one independent warning-band color, all four original
controls, process restarts and withdrawal. Other field/color combinations
retain their separate host and native-menu qualification; this sequence does
not claim exhaustive native combined coverage. Optional diagnostics use the
existing disclosed `v21_metrics_worker.Peer`. RPM uses the original100ms host
feed stub, now implementing the current worker's wait entry point; this is
**not** a measurement of production10ms RPM latency. The paired receiver's
original inputs remain unchanged.

Run `analyze_v24.py <evidence> --hmi-run <name>` only after normal completion.
It requires full230×36 correspondence between observed preferences, actual
uploaded frames and receiver pixels, both flash phases, retained profile bytes
across native HMI restart, separate supervisor restart and exact restoration
of both entire displays. Shut down only the owned HMI afterward and record
its QMP cleanup separately. A physical QNX worker execution/reboot remains a
separate installation gate.

During HMI restart, ordinary Menu input can return to the factory home page.
The retained public2.1 run re-entered through native Radio, the registered
Performance HUD row and its checkbox; its extra input timestamps are retained.
A historical `focused=1` serial line alone is not proof that the menu still owns
focus. Use the current native scene for any such recovery; do not invoke a
callback or rewrite preferences to finish a sequence.

The current restart sequence incorporates that native Media re-entry and checks
the latest observed focus state. The successful retained run executed this
re-entry as extra controller inputs; its original harness snapshot and the
post-run recipe correction are kept distinct. Production source identities
remain identical to the successful run.
