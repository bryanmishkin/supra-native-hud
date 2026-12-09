# Worker-only factory metric correction

**Completed9December:** this exact kit was installed and verified after one normal restart. See [installation evidence](FACTORY-METRICS-INSTALLED-2026-12-09.md). The original preparation instructions below are preserved for transaction provenance; the installed car is now the candidate, not its baseline.

Prepared9December for the next owner-authorized parked-car connection. Current installed public2.1/internal2.4 remains unchanged. This kit targets only that exact installation; it is not a general release or a full installation.

## Exact change

The candidate worker is internal2.4.1/public2.1-corrected-candidate, SHA-256 `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`. Rollback worker is `0e2cf7dadc91ddc6b192b500f9f062ea4b8204f0cd763d4e38f54377a4ec862a`. Supervisor, native menu, preferences, permanent enable, factory configuration and receiver firmware remain unchanged. The exact menu is a read-only companion check for both forward and rollback operations; no remount or menu installation is needed.

Reuse the existing verified access workflow. The9December session is closed; this document does not authorize a new connection. Use the packaged controller's normal permanent transaction, not one-boot arming.

## Short authorized workflow

1. Preserve surviving logs first using `collect-baseline`. Check baseline hashes, current settings/permanent enable, fault state and advancing RPM/heartbeat. Verify the current menu with the packaged `v241_menu_verify.UnchangedMenu` runtime/original checks. Refuse unexpected files or faults.
2. Stage the exact pair using `stage`; the supervisor bytes are identical. Execute the staged worker's `--self-check` and `--self-check-boost-diagnostics` through the established loader-check procedure before stopping the current HUD. The new binary has passed static checks, not physical execution yet.
3. Use `freeze` and verify cooperative cleanup and a clear normal display. Use `switch`, then `activate` with `--menu-package KIT/unchanged-menu`. Permanent enable must remain present throughout. The controller replaces only the worker because unchanged files compare equal.
4. One owner-operated normal iDrive restart. Verify the candidate, advancing RPM/heartbeat, unchanged preferences and permanent enable; confirm boost and gear return through the factory route. Preserve the measured logs. Do not add a five-minute test or repeat already accepted menus.
5. Close access and remove the cable. Continued numeric values after unplugging are useful but are not a cold start. The next ordinary start with ENET absent supplies that final operating-condition check; no forced reconnect or factory-service restart is needed.

If anything fails before activation, keep transaction inhibition and exact rollback. `rollback` with the same unchanged-menu package restores the original worker and permanent enable; it must verify the current menu and read-only filesystem first. Never clear an unknown fault or substitute another baseline.

All controller phases default to an offline plan without `--execute`. The packaged commands accept `--kit`, `--output`, `--ssh-socket` and the unchanged-menu package for activation/rollback. Inspect `--help` and use the established session coordinator; this guide is not an unattended deployment script.

## What is qualified

The original car probe accepted all12 fixed identity/support/metric reads. The corrected host worker replays those response times and tests bounds, loss, recovery, selectable fields and cleanup. The target binary is ARM32/QNX6.5 and passed retained dependency/import checks. These establish a concrete upgrade candidate, not a completed physical installation or cable-free cold-start acceptance. See [car evidence](FACTORY-METRICS-CAR-2026-12-09.md) and [correction results](FACTORY-METRICS-FIX-2026-12-09.md).
