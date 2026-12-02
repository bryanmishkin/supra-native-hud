"""Compare map detail in the receiver framebuffer with the ordered source pictures."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps


def gray(path):
    return cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)


def source_gray(path):
    with Image.open(path) as image:
        return np.asarray(ImageOps.contain(image.convert("L"), (460, 237)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    run = args.run
    cap = run / "captures"
    data = run.parent / "input"
    manifest = json.loads((data / "motion.json").read_text())
    sources = [source_gray(data / p) for p in manifest["frames"]]
    if any(s.shape != sources[0].shape for s in sources):
        raise ValueError("The motion sequence has varying geometry")
    first = gray(cap / "motion-first-cluster.png")
    h, w = sources[0].shape
    # Use the center of the video image to avoid gradients near the edges of the factory slot.
    crop = (w//3, h//4, 3*w//4, 3*h//4)
    x1, y1, x2, y2 = crop
    search_x, search_y = 800, 90
    search = first[search_y:375, search_x:1279]
    scores = []
    for scale in np.arange(.78, 1.10, .005):
        template = cv2.resize(sources[0][y1:y2,x1:x2], None, fx=scale, fy=scale)
        score = cv2.matchTemplate(search, template, cv2.TM_CCOEFF_NORMED)
        _, value, _, loc = cv2.minMaxLoc(score)
        scores.append((value, float(scale), loc[0]+search_x, loc[1]+search_y, template.shape))
    best, scale, x, y, shape = max(scores)
    height, width = shape
    references = [cv2.resize(s[y1:y2,x1:x2], (width, height)) for s in sources]
    rows = []
    for index in range(len(sources)):
        im = gray(cap / f"motion-{index:04d}-cluster.png")[y:y+height, x:x+width]
        values = [float(cv2.matchTemplate(im, src, cv2.TM_CCOEFF_NORMED)[0,0]) for src in references]
        best_index = int(np.argmax(values))
        rows.append(dict(index=index, strongest_source=best_index, strongest_correlation=max(values),
                         own_correlation=values[index], all_correlations=values))
    result = dict(calibration_source=0, calibration_frame="motion-first", framebuffer_crop=[x,y,x+width,y+height],
                  input_roi=list(crop), scale=scale, calibration_correlation=best, frames=rows)
    (cap/"source-matches.json").write_text(json.dumps(result,indent=2))
    print("Calibration:", best, "scale", scale, "box", result["framebuffer_crop"])
    print("source best matches:", [r["strongest_source"] for r in rows])
    print("strongest correlation range:", min(r["strongest_correlation"] for r in rows),
          max(r["strongest_correlation"] for r in rows))
    frames = [Image.open(cap / f"motion-{i:04d}-cluster.png").convert("RGB") for i in range(len(sources))]
    ms = round(1000 / float(manifest["fps"]))
    frames[0].save(run.parent / "supra-v4-apple-maps-receiver.webp", save_all=True, append_images=frames[1:],
                   duration=ms, loop=0, lossless=True, method=4)
    # Preserve real receiver frame timing without synthetic interpolated frames.
    duration = Image.open(run.parent / "supra-v4-apple-maps-receiver.webp")
    print("animation canvas", duration.size, "WebP frames", duration.n_frames)


if __name__ == "__main__":
    main()
