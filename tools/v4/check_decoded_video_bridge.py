"""Compare the reference bridge's decoded-picture output with a recorded J29 boot."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
from unittest.mock import patch

from PIL import Image, ImageOps


class FrameCollector:
    """Accept the bridge's normal chunks in memory and verify their placement."""

    def begin(self, number):
        self.number = number
        self.offset = 0
        self.chunks = 0
        self.digest = hashlib.sha256()

    def sendto(self, piece, _destination):
        width, height, number, offset = struct.unpack_from(">4I", piece)
        if (width, height, number, offset) != (864, 480, self.number, self.offset):
            raise ValueError("Unexpected frame dimensions, sequence or offset")
        self.digest.update(piece[16:])
        self.offset += len(piece) - 16
        self.chunks += 1
        return len(piece)


def check(reference, run, inputs):
    sys.path.insert(0, str(reference))
    from hmiemu.ports.pip_picture import VideoFeed

    trace = (run / "video-frames.json").read_bytes()
    if hashlib.sha256(trace).hexdigest() != "8c37b0e2136d0ed3f5a8a713f400554813b597d68d5ca125f661b7ffc9d88c1e":
        raise ValueError("Expected the original J29 map replay frame ledger")
    selection, = json.loads((run / "session.json").read_text())["events"]
    if (selection["selection"], selection["width"], selection["height"]) != (1, 460, 237):
        raise ValueError("Expected the J29 cluster selection")
    collector = FrameCollector()
    with patch("socket.socket", return_value=collector):
        feed = VideoFeed(0)
    feed.request(selection["selection"], selection["width"], selection["height"])
    pictures = {"transparent": Image.new("RGBA", feed.size)}
    manifest = json.loads((inputs / "motion.json").read_text())
    for path in manifest["frames"]:
        with Image.open(inputs / path) as src:
            pictures[Path(path).name] = ImageOps.contain(src.convert("RGBA"), feed.size)
    chunks = 0
    for row in json.loads(trace):
        collector.begin(row["n"])
        picture = pictures[row["source"]]
        pixels = picture.tobytes("raw", "BGRA")
        if not feed.send_picture(pixels, *picture.size, row["time"]):
            raise ValueError("Decoded picture rejected")
        if collector.offset != 864 * 480 * 4 or collector.digest.hexdigest() != row["video_sha256"]:
            raise ValueError(f"Reassembled picture differs from boot at frame {row['n']}")
        chunks += collector.chunks
    return {"verified_frames": feed.frames, "source_images": len(manifest["frames"]),
            "verified_chunks": chunks, "requested_size": feed.size,
            "scope": "Reassembled bridge output compared to file-fed emulator input. No phone or physical link."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("reference", "run", "inputs"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.reference, args.run, args.inputs), indent=2))
