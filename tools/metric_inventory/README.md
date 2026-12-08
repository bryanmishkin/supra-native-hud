# Metric inventory and emulator test tools

These tools support the [8 December 2026 test report](../../docs/METRIC-EMULATOR-TESTS-2026-12-08.md). They run offline. Firmware, retained receiver images, profile bytes and native libraries are private inputs and are not distributed here.

## Host candidate and regression suite

From the repository root, with Python 3, g++ and sanitizer support:

~~~sh
python tools/metric_inventory/run_host_tests.py \
  --output /absolute/path/to/new-host-results
~~~

The runner retrieves the baseline renderer from local Git commit 927fa95712bfc676b5a99dfa9be84e7d6fe655ba, regenerates its 162-frame oracle, checks the pinned output hash, and runs the candidate catalog/preferences/renderer plus existing layout and callback tests. Fetch the inventory branch if that commit is absent.

Only when LeakSanitizer is unsupported by the host, add --disable-leak-check. AddressSanitizer and UndefinedBehaviorSanitizer remain enabled. Results record the selected setting; a run with this flag does not establish leak freedom.

## Original ARM factory-property parsers

Install Unicorn, Capstone and pyelftools in a suitable Python environment, then supply the exact original private inputs:

~~~sh
python tools/metric_inventory/verify_factory_metric_candidates.py \
  /absolute/path/to/HmiMain3D /absolute/path/to/libhmibase.so \
  --output /absolute/path/to/new-factory-results.json
~~~

The tool checks the original input hashes before executing. It combines native parser execution with separate static constructor-registration checks. Its report discloses the modeled stream and observer boundaries. A passing parser is not evidence of a live signal or known physical units.

## Production reader classes with a fault peer

With g++ and libpcap development files:

~~~sh
python tools/metric_inventory/run_reader_fault_tests.py \
  --output /absolute/path/to/new-reader-results
~~~

Use --pcap-prefix /absolute/path/to/local-pcap-prefix for a local dependency prefix. Use --source-root /absolute/path/to/baseline-checkout to reproduce the original baseline reader run. --cases normal selects a focused smoke run; omitting it selects all twelve supported scenarios.

This runner uses only 127.0.0.1:16801, and refuses to overwrite its result directory. It executes the production acquisition classes without display ownership or full worker handoff. The private original twelve-case run used the baseline source; the portable wrapper also passed a normal-case reproduction.

## Generate synthetic metric frames

~~~sh
g++ -std=c++98 -O2 -DSUPRA_V22 -Isrc \
  tools/metric_inventory/render_metric_replay.cpp \
  src/tach_bitmap.cpp src/hud_core.cpp \
  -o /absolute/path/to/render-metric-replay

/absolute/path/to/render-metric-replay /absolute/path/to/new-frames
~~~

The output is 39 full BGRA frames, corresponding production RLE payloads and a CSV manifest. They exercise ten metrics across all five positions and three layouts, plus units, stale input and an off slot. All input values are synthetic.

## Replay through a prepared receiver

Use the retained prepared 008 images and pinned profile with the existing paired-emulator workflow. Run experiments serially. On Linux, the [EGL host adapter](../../docs/LINUX-EGL-TEST-ADAPTER-2026-12-08.md) is explicitly opt-in. Establish and verify a same-host factory baseline before running the client.

After the paired receiver is ready:

~~~sh
python tools/metric_inventory/replay_metric_frames.py \
  --hmiemu-root /absolute/path/to/pinned-HMIEmu \
  --runtime /absolute/path/to/booted-runtime \
  --profile /absolute/path/to/original-profile \
  --frames /absolute/path/to/generated-frames \
  --output /absolute/path/to/new-replay-results
~~~

The client validates frame indexes, size and independent RLE decoding, pins the profile hash, and connects only to the emulator's loopback port. It waits for complete HUD pixel matches and verifies whole-display restoration. It does not boot the emulator, replace the readiness gate, execute a native settings menu, contact a car or test a DME.

All output directories must be new. Preserve failed attempts rather than overwriting them. The public summary contains sanitized identities; complete local logs and private input receipts should remain outside public Git.
