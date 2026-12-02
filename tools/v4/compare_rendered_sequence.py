"""Compare independently rendered cluster and HUD frames from a V4 replay."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def compare(previous, current):
    delta = np.any(previous != current, axis=2)
    y, x = np.where(delta)
    return {
        "changed_pixels": int(x.size),
        "bounds_exclusive": [int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1] if x.size else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    captures = args.run / "captures"
    stages = list(json.loads((captures / "render.json").read_text()))
    playback = [s for s in stages if s.startswith("frame-") or (s.startswith("motion-") and s[7:].isdigit())]
    report = {}
    for screen in ("cluster", "hud"):
        def read(label):
            with Image.open(captures / f"{label}-{screen}.png") as im:
                return np.asarray(im.convert("RGB"))
        steps = []
        for before, after in zip(playback, playback[1:]):
            steps.append({"from": before, "to": after, **compare(read(before), read(after))})
        report[screen] = {
            "baseline_to_cleared": compare(read("baseline"), read("cleared")),
            "sequence_changes": steps,
            "changed_steps": sum(step["changed_pixels"] > 0 for step in steps),
            "distinct_framebuffers": len({hashlib.sha256(read(label)).digest() for label in playback}),
        }
    (captures / "sequence-comparison.json").write_text(json.dumps(report, indent=2))
    for screen, data in report.items():
        print(screen, data["distinct_framebuffers"], "distinct frames,", data["changed_steps"],
              "changing transitions,", data["baseline_to_cleared"]["changed_pixels"], "cleanup pixel differences")


if __name__ == "__main__":
    main()
