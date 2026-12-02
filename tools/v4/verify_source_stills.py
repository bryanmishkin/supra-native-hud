"""Verify held navigation stills against the receiver calibration from the motion run."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("calibration", type=Path)
    args = parser.parse_args()
    fit = json.loads(args.calibration.read_text())
    scale = fit["scale"]
    src_left, src_top, _, _ = fit["input_roi"]
    dst_left, dst_top, _, _ = fit["framebuffer_crop"]
    origin = (dst_left - src_left * scale, dst_top - src_top * scale)
    results = {}
    for idx, source in enumerate(sorted(args.inputs.glob("*.png"))):
        with Image.open(source) as im:
            ref = np.asarray(ImageOps.contain(im.convert("L"),(460,237)))
        h, w = ref.shape
        left, top, right, bottom = w//3, h//4, 3*w//4, 3*h//4
        reference = ref[top:bottom,left:right]
        template = cv2.resize(reference, None, fx=scale, fy=scale)
        x = round(origin[0] + left * scale)
        y = round(origin[1] + top * scale)
        name = f"frame-{idx:03d}-{source.stem}-cluster.png"
        buf = cv2.imread(str(args.run / "captures" / name), cv2.IMREAD_GRAYSCALE)
        height, width = template.shape
        # Leave two pixels for fractional-position and image resampling conventions.
        cand = buf[y-2:y+height+2, x-2:x+width+2]
        fit_map = cv2.matchTemplate(cand, template, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(fit_map)
        xx, yy = x-2+loc[0], y-2+loc[1]
        results[source.stem] = dict(receiver_frame=name, correlation=score,
                                    matched_box=[xx,yy,xx+width,yy+height])
    (args.run / "captures" / "source-still-matches.json").write_text(json.dumps(results,indent=2))
    print(json.dumps(results))


if __name__ == "__main__":
    main()
