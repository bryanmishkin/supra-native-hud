# Larger windshield factory surface — live result, 30 November 2026

The owner explicitly requested completion of the prepared factory RGB, grid and measurement cases after the read-only baseline. The parked session ran all three cases on the pinned installed receiver. This supersedes the earlier baseline-only disposition for these exact completed cases; V2 execution and arbitrary custom uploads were not performed.

## Observed outcome

| Case | Machine evidence | Human/photo evidence |
| --- | --- | --- |
| RGB, selector 0 | Exact identity hashes, pre-stop ACK, start ACK, 30-second window, first cleanup STOP ACK | Owner: “A colored rectangle much bigger than the old strip.” IMG_2252 shows a broad cyan rectangle on the windshield. Owner confirmed both displays clear afterward. |
| Grid, selector 0x5c | Same successful start/stop sequence | First viewing window possibly missed; owner requested one repeat. Repeat also passed all ACKs. Owner confirmed grid visible on windshield. IMG_2256 shows a rectangular grid and three circles. Owner confirmed disappearance and normal displays. |
| Measurement, selector 0x5d | Same successful start/stop sequence | Two photographs show five marker rows, thirteen columns including outer columns, and center markings on the windshield. The sharper photograph resolves details absent from the first. Owner confirmed fully gone and both displays normal afterward. |

Every execution used the prepared runner, unchanged 30-second windows and bounded inverse command. No session unlock, coding, firmware change or uploaded-image binding was used. The repeat was for a missed observation, not a strip/Hz experiment. Cluster rendering and the exact behavior of speed/warnings during drawing were not independently established by the provided photos; normal displays after each cleanup were owner-confirmed. Small bright marks overlap the lower-right photo area and are not identified here.

The 408×132 size is grounded in the traced factory scene/assets. These photos prove live larger-area factory pattern rendering, not a calibrated measurement of all physical pixels, an arbitrary custom framebuffer, or general warning-safe ownership. The factory solid-brush and named-bitmap branches are externally reachable on this installed firmware. Uploaded-image access remains a separate unresolved task.

## V1 preservation and helper correction

The first pause attempt stopped before issuing a stop: the helper incorrectly required resident.status to exist while V1 was running. The resident source writes that file only at terminal exit. The local helper now accepts proven file absence before the cooperative stop, while still requiring healthy running state, all hashes, CLEAN acknowledgement, terminal STOPPED and absence of worker resources afterward. Existing unreadable files remain failures. Ten pause/capture/return tests, including absence and unreadability regressions, passed; eleven diagnostic runner tests passed. No installed V1 binary or configuration was edited.

The corrected pause passed all 15 file checks and CLEAN/STOPPED admission. Post-display capture again passed all 15 installed-file checks. Owner performed a normal iDrive restart and confirmed V1 visible and updating. After reopening the existing SSH access and verifying the retained host key, verify-return passed: all 15 files match, healthy running worker, advancing heartbeat and RPM/frame samples. V1 is restored and left running.

Private session: car-baseline-2026-11-30-103955. It retains exact request/reply journals, both pause attempts, post-capture, executed tool copies and four original photos. No proprietary files are committed to Git.
