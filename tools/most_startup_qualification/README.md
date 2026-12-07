# Offline MOST startup qualification

Current decision: **reject the old provider-owned timed dependency**. This folder contains isolated evidence tools, not a vehicle installer. See `docs/V3-MOST-STARTUP-QUALIFICATION-2026-12-07.md`.

- `verify_provider_timer.py --starter ABSOLUTE_CAPTURED_STARTER --out NEW_PRIVATE_JSON` executes original pinned ARM code with disclosed fixtures. It requires the existing analysis environment (Unicorn, pyelftools) and the original captured starter. Assertions cover missing-provider/early-exit failures, live timeout, readiness, and post-start exit. Negative qualification cases are successful test assertions, not successful startup capture.
- `run_qnx_name_probe.py --out NEW_PRIVATE_DIRECTORY` builds and boots the standalone namespace probe using the already-local licensed SDK/runtime Docker image. It runs a QNX6.5 x86 guest without a NIC, not the head unit. Compiler, kernel, libc, executable, image and log identities remain in its output directory. It checks all individual pass/absence/duplicate markers.
- The private recovery package retains the local runtime-image Dockerfile (retained SDK image plus distribution QEMU), unsuccessful boot attempts and accepted guest logs. No SDK/license or proprietary input belongs in Git.
- `../v3_most_20261203/prepare_early_config.py` refuses ordinary generation. Its `--reproduce-rejected-draft` switch produces only the old rejected research configuration and exact rollback. It is not a replacement architecture or installation approval.

Keep the archived early-capture kit available. Do not repoint the V2.1 resident, run a live interface, or deploy these probes. Morning incident logs are the next-car first action; qualified MOST capture precedes the independent gear diagnostic.
