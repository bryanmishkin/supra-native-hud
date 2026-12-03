"""Compare the retained head-unit playback and cluster marker observations."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def read_evidence(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected evidence file: {path.name}")
    return data


def compare(outputs):
    playback = outputs / "canvas-binding-live-2026-11-19/height-mode-live/system-log.txt"
    log = read_evidence(playback, "ae7112a2bee0650f8cb26e69e384de055dc816ea25e2732a2315ad335248b2dd")
    urls = re.findall(r"mmr:\s+value = (screen:/\S+)", log.decode(errors="replace"))
    destinations = [parse_qs(urlsplit(url).query) for url in urls]
    trial = outputs / "corrected-canvas-live-2026-11-19"
    result = read_evidence(trial / "native-day-sessionfix/result.json",
                           "03e67aa6ec3910c0bccc3158f0238279435cee57587c3f803b69105370b001cc")
    observation = read_evidence(trial / "native-day-observation.json",
                                "0d664323cdf4fe9441071e30164e7639d9aafbbd89b378a8a4055a12c5a45439")
    trace = json.loads(result)["producer_output"]
    first = re.search(r"^FIRST_POST id=(\d+) display_index=(\d+) pipeline=(\d+) stride=(\d+)", trace, re.M)
    snapshots = re.findall(r"ACTIVE_OUTPUT_BEGIN phase=(\S+)\n(.*?)ACTIVE_OUTPUT_END read_error=0 truncated=0", trace, re.S)
    states = []
    for phase, snapshot in snapshots:
        fields = dict(re.findall(r"^(device_id|video mode|scene|windows|mirror mode) = (.+)$", snapshot, re.M))
        planes = re.findall(r"plane \d+ \{\n  pipeline id = (\d+).*?\n  source = ([^\n]+)\n\}", snapshot, re.S)
        states.append({"phase": phase, "output": fields, "plane_sources": dict(planes)})
    if not first or len(destinations) != 2 or len(states) != 2:
        raise ValueError("Missing playback URL, marker post or active-output snapshot")
    return {"playback_destinations": destinations, "marker_first_post": dict(zip(
                ("window_id", "display_index", "pipeline", "stride_bytes"), map(int, first.groups()))),
            "marker_outputs": states, "owner_observation": json.loads(observation),
            "scope": "Separate historical runs. Neither includes captured CarPlay pixels on the marker window."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outputs", type=Path, help="Root of the retained November captures")
    print(json.dumps(compare(parser.parse_args().outputs), indent=2))
