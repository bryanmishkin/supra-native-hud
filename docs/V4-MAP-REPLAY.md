# Supra V4 cluster map replay

The J29 008 instrument cluster rendered recorded Apple Maps motion in a fresh paired cluster/HUD emulator boot. The source contributor identified the recording as Apple Maps on a different vehicle's CarPlay cluster. The replay supplied stabilized map pixels to the emulator's negotiated 460 × 237 video input. It exercised the receiver through guidance startup, frame changes, and guidance withdrawal.

| Source | Receiver evidence |
| --- | --- |
| Apple Maps recording | 26 sampled frames spanning five seconds at 5 Hz. The closest matching source frame was correct for every receiver capture, with correlation from 0.99705 to 0.99920. |
| Google Maps photograph | One still, correlation 0.9824. The source photograph already contains ghosting. |
| Waze photograph | One still, correlation 0.9970. |
| Factory displays | Speed, READY and the refuel warning remained visible. Map frame changes affected zero HUD pixels. Both complete displays returned exactly to their own pre-session baselines. |

The source-side test used the Toyota S18T PSdZData 4.51.24 Full head-unit package SWFL 0000271a.007_095_001. An offline ARM emulator executed the stream-type dispatch instructions from its CarPlay library and stopped at the selected destination. Type 110 reached the screen setup branch. Type 111, used for an alternate screen, reached the default skip branch. All seven configured screen resolutions share a UUID and window name. Extra resolutions alone do not resolve the observed dispatch behavior. Matching these packaged bytes to the installed head unit, negotiating a live secondary stream with an iPhone, and verifying the physical transport are open.

## Reproduction

Set S18T_SWFL to the original package file, ARM_QEMU to the system ARM emulator executable and APPLE_MAPS_RECORDING to the original published video. Run these commands from the repository root. The scripts verify their source hashes.

```sh
python3 tools/v4/check_source_streams.py "$S18T_SWFL" --qemu "$ARM_QEMU"
python3 tools/v4/extract_map_clip.py "$APPLE_MAPS_RECORDING" /tmp/supra-v4-apple-map-input
```

The evidence archive contains the source and receiver frames, session results and native dispatch result. Each boot's captures directory includes its comparison report. The Apple Maps run used boot-02 and the Google Maps and Waze run used boot-03.

## Public source material

- [Apple Maps recording](https://github.com/luka-dev/mib2q-carplay-rgi/issues/40#issuecomment-6194890855)
- [Google Maps photograph](https://github.com/MacsInSpace/mib-cluster-map/issues/97)
- [Waze photograph](https://github.com/luka-dev/mib2q-carplay-rgi/issues/40#issuecomment-6186996990)

## NBT Evo CarPlay Advanced 1.6.3 on the J29

The December 2 release notes address a J29/A90 report of incorrect and flickering turn arrows on the cluster and HUD with Apple Maps and Google Maps. The maintainer says the report lacked a vehicle log. The changes cover arrow selection from exit angle, retaining a pending maneuver for up to eight seconds, preserving fields across partial updates, and waiting one second before redrawing a changed arrow or street for the same maneuver. These are test cases for factory guidance while a V4 map is visible. The release notes provide no evidence that the J29 negotiated alternate-screen video. The pacing measurements in the same release came from a MINI 6WB bench.

- [Upstream release notes, tag UpdateFileOnly7](https://github.com/bugfinderx/Carplay-advanced-installer/releases/tag/UpdateFileOnly7)
- [nbtevo-carplay-advanced-1.6.3.zip](https://github.com/bugfinderx/Carplay-advanced-installer/releases/download/UpdateFileOnly7/nbtevo-carplay-advanced-1.6.3.zip) (1,169,264 bytes). GitHub lists SHA-256 `b02cdd62064d7302cc08cdb044d8e71d4b5ca348944e0a16ab935a8d24a1191d`.
