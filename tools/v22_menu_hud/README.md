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
