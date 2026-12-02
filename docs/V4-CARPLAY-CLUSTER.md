# Supra V4 | CarPlay maps on the instrument cluster

Checkpoint on December 2, 2026. Baseline 738a26d. The paired J29 008 emulator has already displayed externally supplied video on the instrument cluster. The remaining source question is whether the Supra's NBT Evo CarPlay host negotiates a second map display with the iPhone. The physical head-unit-to-cluster video path and factory-warning priority with a map active also remain unverified.

## Reproduced receiver evidence

I reanalyzed the archived December 1 emulator run. All 12 held cases recorded cluster selection 1 at 460 × 237, scale 1. The host supplied 264 performance frames across the run. In the first held capture, 18,781 cluster pixels differ from baseline. The cluster and HUD each return to baseline with zero changed pixels after cleanup. The held-frame change includes all factory state changes. Its bounding rectangle cannot establish the usable map area. The original screenshots show performance graphics and factory guidance. They contain no CarPlay maps.

The source report records 34 acknowledged guidance transactions. The archive is named hud-video-header-destination-2026-12-01 in the original project outputs. Reproduce from the V4 worktree with Pillow installed.

```sh
python3 tools/v4/check_cluster_capture.py /path/to/hud-video-header-destination-2026-12-01
```

V3 documents the underlying paired boot, screenshots, and cleanup in [the December 1 destination comparison](HUD-FULL-AREA-ACCEPTANCE-2026-11-30.md#external-video-header-destination-comparison). The [producer replay](HUD-FULL-AREA-ACCEPTANCE-2026-11-30.md#updated-upstream-producer-replay--december-1) records a newer upstream Supra cluster profile. That run withheld video while waiting for a HUD request. The positive cluster video result comes from the separate destination comparison.

## Sources by app

| iPhone app | Evidence for cluster graphics on other vehicles | Supra status |
|---|---|---|
| Apple Maps | BMW's i4/iX launch material shows Apple Maps in the instrument cluster. The community iDrive 7 project also names Apple Maps. | No J29 second-display negotiation, Apple Maps capture, or cluster replay established. |
| Google Maps | The community iDrive 7 project explicitly identifies Google Maps as a CarPlay cluster video source. The Google Maps community also reports maneuver guidance, which cannot independently establish a moving map. | No J29 second-display negotiation, Google Maps capture, or cluster replay established. |
| Waze | Waze documents instrument cluster support in compatible vehicles. The community iDrive 7 project identifies Waze as a CarPlay cluster video source. | No J29 second-display negotiation, Waze capture, or cluster replay established. |

Apple describes how a navigation app supplies a dedicated map scene when the vehicle supports an instrument-cluster display. The iDrive 7/MGU project reports receiving a second H.264 stream for these three apps. Its head unit and renderer differ from the J29 NBT Evo. That report establishes a relevant BMW implementation and provides no J29 transport trace. The V1/V2 HUD bitmap and the iDrive 6 CarPlay guidance graph establish paths for different payloads. Turn instructions, main-screen video, and Android Auto captures cannot individually settle the second-display CarPlay question.

- [Apple CarPlay Developer Guide, page 54](https://developer.apple.com/download/files/CarPlay-Developer-Guide.pdf#page=55)
- [BMW i4/iX media launch, slide 54](https://www.bmwgroup-werke.com/content/dam/grpw/websites/bmwgroup_com/ir/downloads/en/2021/bmw-i4---ix-media-launch-/BMW_iX_i4_Media%20Launch_online.pdf#page=54)
- [Community iDrive 7/MGU implementation](https://github.com/robertnisipeanu/idrive-apps/blob/main/native/waze-on-cluster/README.md)
- [Waze Help](https://support.google.com/waze/answer/9123774)
- [Google Maps community observation](https://support.google.com/maps/thread/358001685)
- [NBT Evo and J29 comparison at the baseline](PIP-G30-REFERENCE-2026-11-18.md)

## Outstanding validation

The Xcode simulator service refused the local device query. No live app or paired receiver boot ran during this checkpoint. The new checker operates on saved framebuffer PNGs and the run's JSON. For app-level proof, obtain consecutive cluster-specific frames during navigation for each app, retain the app/device versions and the corresponding host display-role evidence, then replay them through the paired 008 receiver. Test factory warning appearance, priority, withdrawal, and the restoration of normal instruments before claiming coexistence. Physical transfer requires separate evidence from an actual J29. No receiver flash or vehicle connection occurred.
