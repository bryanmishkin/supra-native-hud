# Non-flashing activation evidence

These tools inspect disposable emulator state and execute bounded original-code
fixtures. They do not connect to a vehicle, install a component, or provide an
application loader. See [findings and activation boundary](../../docs/V3-NONFLASH-ACTIVATION-2026-12-04.md).

- `observe_names.py`: read-only paired-emulator OS ResourceManager observation.
  Uses the established local debugger port and a temporary instruction
  breakpoint, removed before reading. No memory/register writes or native calls.
- `audit_names.py`: replays the original hash/lookup against the captured owner,
  buckets and records, with a fresh CPU context per independent lookup. Asserts
  exact original inputs and complete-display cleanup. It does not simulate a
  server or an executable admission result.
- `verify_services.py`: executes Supra GALcore's registration prefix and the
  retained Mid Dynamic Loader initializer/task prefixes. Every modeled OS
  boundary is recorded. Validates native boot tables and section metadata.
  Neither modeled task creation nor a reached registration call establishes
  external accessibility or acceptance of an uploaded application.

From the repository, using existing private inputs:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/audit_names.py \
  --workspace ../.. \
  --run ../../outputs/v3-nonflash-activation-2026-12-04/paired-a \
  --output /absolute/new/namespace-review.json
../analysis-venv/bin/python tools/v3_activation_20261204/verify_services.py \
  --workspace ../.. --output /absolute/new/service-review
```

Both output destinations must be new; create their parent directories first.
The already completed paired observation need not be rerun for native lookup or
service-prefix validation. Its frozen observer is in `paired-a/source/` and its
original run configuration/console remain private. To obtain a genuinely new
snapshot, use the existing `stock-service-environment/prepare.py`/`run.py`
workflow with this observer and a new isolated directory, serially with any
other paired run. Never overwrite a completed scene directory.

Successful evidence: `namespace-with-loader-server.json`, `services-final/report.json`.
The original lookup-context failure and traced controls remain retained. No
firmware, profile, descriptor payloads or generated binaries belong in Git.
