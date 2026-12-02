"""Compare retained emulator PNGs and summarize the corresponding receiver report."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops


def compare(first, second):
    with Image.open(first) as a, Image.open(second) as b:
        if a.size != b.size:
            raise ValueError(f"Different framebuffer sizes: {a.size} and {b.size}")
        diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        mask = diff.convert("L", (1, 0, 0, 0))
        for channel in diff.split()[1:]:
            mask = ImageChops.lighter(mask, channel)
        return {"changed_pixels": mask.width * mask.height - mask.histogram()[0],
                "bounding_box": mask.getbbox()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    folder = parser.parse_args().archive / "normal"
    report = json.loads((folder / "sink-watch-video-report.json").read_text())
    comparisons = {}
    for screen in ("cluster", "hud"):
        baseline = folder / f"baseline-{screen}.png"
        comparisons[screen] = {
            "baseline_to_cleared": compare(baseline, folder / f"sink-watch-video-cleared-{screen}.png"),
            "baseline_to_first_held": compare(baseline, folder / f"state-2-plane-1-frame-22-{screen}.png"),
        }
    result = {
        "source": folder.parent.name, "cases": len(report["cases"]), "frames": report["performance_frames"],
        "sink_selections": sorted({tuple(c.get("selection") or c["requested_selection"]) for c in report["cases"]}),
        "transactions": len(report["transactions"]), "cleanup_errors": report["cleanup_errors"],
        "screens": comparisons,
    }
    print(json.dumps(result, indent=2))
    if any(v["baseline_to_cleared"]["changed_pixels"] for v in comparisons.values()):
        raise SystemExit("Cleanup framebuffer mismatch")
    if not comparisons["cluster"]["baseline_to_first_held"]["changed_pixels"]:
        raise SystemExit("No visible change on cluster")


if __name__ == "__main__":
    main()
