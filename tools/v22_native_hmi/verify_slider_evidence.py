#!/usr/bin/env python3
"""Verify the saved native rotary-RPM rehearsal, without starting any runtime."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path

from PIL import Image


def verify(run):
    raw = (run / "serial.log").read_bytes()
    serial = raw.decode(errors="replace").replace("\r", "")
    first_confirm = serial.index("SUPRA_NATIVE_CALLBACK saveRpm\n")
    rotation = serial[:first_confirm]
    assert rotation.count("SUPRA_NATIVE_CALLBACK previewRpm\n") == 2
    assert "shift-rpm absent" in rotation
    assert "shift-rpm 6600" in rotation and "shift-rpm 6700" in rotation
    split = serial.index("SUPRA_EMULATED_RESTART_OLD_PID_GONE")
    before, after = serial[:split], serial[split:]
    assert serial.count("SUPRA_NATIVE_RESTART_REQUEST") == 1
    for value in ("dashboard-mode off", "shift-light-enabled off", "shift-mode flash", "shift-rpm 6700"):
        assert value in before and value in after, value
    assert "focused=1 rpmFocused=0 dashboard=0 enabled=0 flash=1 rpm=6700" in after
    for part in (before, after):
        assert "SUPRA_NATIVE_INPUT_FOCUS_READY" in part
    first = re.search(r"HmiMain3D exec process pid=(\d+)", before)
    second = re.search(r"IDRIVE_ANGLE_PROVIDER_HANDSHAKE pid=(\d+)", after)
    assert first and second and first[1] != second[1]

    stages = {
        "02-slider-initial": ("6500 RPM", 55),
        "03-saved-one-turn": ("6600 RPM", 56),
        "04-saved-two-turns": ("6700 RPM", 57),
        "05-confirmed": ("6700 RPM", 57),
        "06-saved-decrease": ("6600 RPM", 56),
        "08-reopened-saved": ("6600 RPM", 56),
        "08b-restored-6700": ("6700 RPM", 57),
        "11-rpm-after-restart": ("6700 RPM", 57),
        "12-rapid-upper-bound": ("7000 RPM", 60),
        "13-rapid-return": ("6700 RPM", 57),
    }
    captures = []
    for name, (label, position) in stages.items():
        scene = (run / (name + ".native.html")).read_text()
        values = {k: html.unescape(v) for k, v in re.findall(
            r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"', scene)}
        assert values["110007.0.Text"] == label, name
        for field, expected in (("Value", position), ("MinValue", 0), ("MaxValue", 60), ("NumberOfSteps", 61)):
            assert int(values["110008.0." + field]) == expected, (name, field)
        image = run / (name + ".png")
        with Image.open(image) as im:
            assert im.size == (1440, 540)
        captures.append({"file": image.name, "sha256": hashlib.sha256(image.read_bytes()).hexdigest(),
                         "native_label": label, "native_position": position})
    inputs = [json.loads(line) for line in (run / "input-events.jsonl").read_text().splitlines()]
    assert {"cw", "ccw", "select", "back"} <= {event["action"] for event in inputs}
    assert "shift-rpm 7000" in after and "shift-rpm 6700" in after
    return {"passed": True, "native_processes": [first[1], second[1]],
            "serial_sha256": hashlib.sha256(raw).hexdigest(), "screenshots": captures,
            "scope": "Native HMI actions, save-on-turn rotation, confirm without changing the saved value, Back retaining the last saved turn, application-process restart persistence, rapid turns and upper-bound clamping. Separate visual review required; image checks here establish identity/dimensions only. Not physical knob, whole-head-unit reboot or installation qualification."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.run)
    with args.output.open("x") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(json.dumps(result))
