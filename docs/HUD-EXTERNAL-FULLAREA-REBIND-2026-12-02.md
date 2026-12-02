# External uploads combined with full-area stock replacement

This experiment tests whether externally uploaded full408×132 bitmap resources become the source for TestBmp when its proven inactive-wrapper replacement runs. It combines existing commands in both publication orders; it does not inject a binding, modify assets, or patch the receiver.

## Exact experiment

The paired emulator boots from eight hash-verified original copies. A read-only debugger observer records TestBmp's provider, resolved name, native bitmap pixel hash, inactive wrapper and GPU lifecycle. External Guidance B006 handle200 receives alternating408×132 performance images at owned IDs0x01000008/09. Guidance reference method14 and diagnostic TestBmp5c/5d replacement are interleaved: four selector-before-reference cases, then four reference-before-selector cases. Owned old IDs are removed and their absence verified. The graph is initialized once, not reconstructed for every frame.

Run A accepts all eight uploads. All eight settled full-area frames match their corresponding factory bitmap; none match custom artwork. Sixteen TestBmp native binds use inactive wrappers. The provider remains0x29ce6c8, with lookup0x2e9de4, resolving only the expected compiled5c/5d names. One earlier PNG still shows the previous factory frame; the later settled capture is correct. This distinguishes delayed export from custom binding.

No Guidance binds occur while TestBmp is active. That limits run A: successful upload ACKs are not a positive proof of custom consumer binding. Run B attempts visible controls before TestBmp starts and after STOP while the Guidance reference remains installed. Both fail to render the oversized Guidance image; zero Guidance binds are recorded. All eight settled TestBmp frames still match factory images. Fourteen TestBmp binds are recorded, all inactive; both displays clear exactly and execution errors are empty. Upload acceptance is therefore not counted as a successful custom binding in either consumer.

Both displays in A clear exactly to baseline; observer and protocol errors are empty. These results exclude this two-interface ordering combination as a demonstrated bridge. They do not establish universal absence of another stock package-admission interface.

## Why replacement alone does not connect the source

The traced operation is `selector -> compiled name -> named provider -> new inactive wrapper -> consumer assignment`. The upload operation inserts a numeric image into an application-owned registry. A successful wrapper replacement does not convert a numeric image ID into a named package entry.

Existing exact008 source tests already execute256 selector cases and1024 input records: TestBmp's callback reads only selector/RGB/enable and leaves its provider pointer unchanged. Those bounded tests are historical evidence, not a new experiment here. The missing contract remains external named-package admission or an exposed operation assigning that provider/consumer to an uploaded resource. No unsupported packet fields or invented interface are treated as that contract.

## Reproduction and scope

From the private workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/external-fullarea-rebind/prepare.py --workspace . --experiment outputs/new-fullarea-rebind
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/external-fullarea-rebind/run.py --workspace . --experiment outputs/new-fullarea-rebind
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/external-fullarea-rebind/analyze.py outputs/new-fullarea-rebind
```

Each run retains its executed source snapshot, requests/replies, native observations, screenshots and cleanup report. Native hash reads use read-only debugger breakpoints and affect timing; no refresh-rate claim follows. Test values are synthetic. V1/V2, original receiver files and the car are unchanged. No full-area custom car test or installation is qualified.

## Resource-size constraint and limits

The existing [road image limit evidence](HUD-ROAD-IMAGE-LIMITS-2026-11-30.md) already establishes dimension narrowing and independent row-fit checks. It explains why the previous230×36 positive result cannot be generalized to408×132 Guidance images. These checks were not removed or bypassed. No full-area source handoff can be inferred from using the same GPU wrapper class.

Both runs demonstrate reproducible failure of this existing-interface combination; they do not complete the user’s goal. Named composite admission, an external provider replacement operation, or a supported runtime resource extension would require separate affirmative evidence. This experiment supplies none of those interfaces and does not assert they are impossible.

## Verified backup

Implementation commit `001a98c` on `v2-ux`. [Private Drive evidence](https://drive.google.com/file/d/1Yn8uuT2VyXlEiHE7h1sx3UFjymuFFQDq/view?usp=drivesdk):225174 bytes; MD5 `807935fddab6dc70fea110f94edf73da`; SHA256 `3a47182c1bb8d749794ed67ba9dbe3824233b778b20df21f95b55c67859481a5`. All422 archived files verified against their hash inventory; Drive size and MD5 match. Permissions list only the owner. Eight protected originals verified unchanged. Firmware and emulator working copies are excluded.
