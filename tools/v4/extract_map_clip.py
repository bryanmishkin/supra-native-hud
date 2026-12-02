"""Extract a fixed cluster-map region from a recording of the Apple Maps day/night test.

Source: luka-dev/mib2q-carplay-rgi issue 40, comment 6194890855.
The camera moves. Register each frame against the surrounding dash so that
the car's own instruments are excluded. Fail if registration loses its anchors.
"""
import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np


def extract(movie, output):
    expected = "2ddf335dd383884ad1f296e73207e9d97c86f0a24636167fbbe839cf515994f1"
    if hashlib.sha256(movie.read_bytes()).hexdigest() != expected:
        raise ValueError("This calibration applies only to the documented source recording")
    source = cv2.VideoCapture(str(movie))
    reference_index = 145
    source.set(cv2.CAP_PROP_POS_FRAMES, reference_index)
    ok, reference = source.read()
    if not ok or reference.shape[:2] != (720, 1280):
        raise ValueError("Unexpected reference frame")
    feature_mask = np.zeros(reference.shape[:2], np.uint8)
    feature_mask[157:540, 250:1150] = 255
    feature_mask[245:456, 435:1035] = 0
    detector = cv2.SIFT_create()
    ref_points, ref_features = detector.detectAndCompute(reference, feature_mask)
    matcher = cv2.BFMatcher()
    sequence = output / "apple-maps"
    sequence.mkdir(parents=True, exist_ok=True)
    names, evidence = [], []
    for index in range(135, 288, 6):
        source.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, image = source.read()
        if not ok:
            raise ValueError(f"Missing source frame {index}")
        pts, features = detector.detectAndCompute(image, None)
        matches = [a for a, b in matcher.knnMatch(ref_features, features, k=2)
                   if a.distance < 0.70 * b.distance]
        if len(matches) < 14:
            raise ValueError(f"Insufficient dash features on frame {index}")
        src = np.float32([pts[m.trainIdx].pt for m in matches])
        dst = np.float32([ref_points[m.queryIdx].pt for m in matches])
        matrix, valid = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
        if matrix is None or int(valid.sum()) < 14:
            raise ValueError(f"Could not stabilize frame {index}")
        stabilized = cv2.warpPerspective(image, matrix, (1280, 720))
        crop = stabilized[291:396, 590:863]
        filename = sequence / f"frame-{index:04d}.png"
        if not cv2.imwrite(str(filename), crop):
            raise OSError(filename)
        names.append(str(filename.relative_to(output)))
        evidence.append({"source_frame": index, "dash_matching_inliers": int(valid.sum())})
    source.release()
    (output / "source-registration.json").write_text(json.dumps({
        "source_url": "https://github.com/luka-dev/mib2q-carplay-rgi/issues/40#issuecomment-6194890855",
        "source_sha256": expected, "source_fps": 30, "reference_frame": reference_index,
        "reference_crop_xyxy": [590, 291, 863, 396], "frames": evidence
    }, indent=2))
    manifest = output / "motion.tmp"
    manifest.write_text(json.dumps({"fps": 5, "frames": names}, indent=2))
    manifest.replace(output / "motion.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    extract(args.recording, args.output)
