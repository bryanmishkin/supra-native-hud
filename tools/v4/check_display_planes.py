"""Summarize display and capture channel programming from an offline J29 graphics-board log."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

WRITE = re.compile(rb"^ipu([12]): write ([0-9a-f]+) = ([0-9a-f]+) ")


def channel_layout(registers, channel):
    # Each CPMEM channel contains two 160-bit words in 32-byte slots.
    base = 0x100000 + 64 * channel
    words = []
    for block in (base, base + 32):
        if any(block + 4 * i not in registers for i in range(5)):
            return None
        words.append(sum(registers[block + 4 * i] << (32*i) for i in range(5)))
    def field(word, bit, count):
        return (words[word] >> bit) & ((1 << count) - 1)
    return {"width": field(0,125,13)+1, "height": field(0,138,12)+1,
            "stride_bytes": field(1,102,14)+1,
            "buffer_addresses": [hex(field(1,bit,29)*8) for bit in (0,29)]}


def snapshot(registers):
    enabled = []
    for bank, offset in enumerate((0x8004, 0x8008)):
        value = registers.get(offset, 0)
        enabled.extend(bank*32+i for i in range(32) if value >> i & 1)
    return {"enabled_channels": enabled,
            "channel_layouts": {k:channel_layout(registers,k) for k in enabled}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--gpu-routes", type=Path,
                        help="Compare actual GPU reads and display copies with channel addresses")
    args = parser.parse_args()
    log = args.run / "q_log.txt"
    markers = json.loads((args.run / "register-markers.json").read_text())
    markers["end_of_log"] = log.stat().st_size
    registers = {1:{}, 2:{}}
    histories = {1:Counter(), 2:Counter()}
    stage_results = {}
    gpu_registers = {"base": set(), "features": set()}
    with log.open("rb") as stream:
        line = stream.readline()
        for stage, end in markers.items():
            while line and stream.tell() <= end:
                if line.startswith(b"gpu3d: write 41c = "):
                    gpu_registers["base"].add(int(line.split()[4], 16))
                elif line.startswith(b"gpu3d: read 034 = "):
                    gpu_registers["features"].add(int(line.split()[4], 16))
                match = WRITE.match(line)
                if match:
                    unit = int(match[1])
                    offset, value = (int(x,16) for x in match.groups()[1:])
                    registers[unit][offset] = value
                    if offset in (0x8004, 0x8008):
                        histories[unit][(offset, value)] += 1
                line = stream.readline()
            stage_results[stage] = {i:snapshot(r) for i,r in registers.items()}
    if not all(histories[i] for i in (1,2)):
        raise ValueError("Missing channel enable observations")
    masks = {i:[{"bank_offset":hex(k), "mask":hex(v), "writes":n}
                for (k,v),n in sorted(hist.items())] for i,hist in histories.items()}
    with log.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    result = {"log_sha256":digest, "enable_writes":masks, "stages":stage_results}
    if args.gpu_routes:
        routes = json.loads(args.gpu_routes.read_text())
        with (args.run / "gt.gpu3d").open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != routes["trace_sha256"]:
                raise ValueError("GPU routes belong to a different boot")
        if any(len(values) != 1 for values in gpu_registers.values()):
            raise ValueError("GPU translation changed or was unavailable")
        features, = gpu_registers["features"]
        recorded_base, = gpu_registers["base"]
        base = 0 if features & 0x00400000 else recorded_base
        def physical(address):
            value = int(address, 16)
            if value >= 0x80000000:
                raise ValueError("Page translation needed for this GPU address")
            return base + value
        display_sets = {1:set(), 2:set()}
        register_sets = {1:set(), 2:set()}
        motion_frames = 0
        for mark, stage in routes["stages"].items():
            planes = stage_results[mark]
            for unit in (1,2):
                channel = planes[unit]["channel_layouts"][23]
                register_sets[unit].update(int(a, 16) for a in channel["buffer_addresses"])
                display_sets[unit].update(physical(a) for a,w,h in stage["display_buffers"]
                                          if (w,h) == (channel["width"],channel["height"]))
            if not mark.startswith("motion-") or not mark[7:].isdigit():
                continue
            capture = planes[1]["channel_layouts"][0]
            active = {physical(a) for a,w,h in stage["sampled_textures"]
                      if (w,h) == (864,480)}
            if active != {int(a,16) for a in capture["buffer_addresses"]}:
                raise ValueError(f"Capture and video texture disagree at {mark}")
            if capture["stride_bytes"] != 864 * 4 or capture["height"] != 480:
                raise ValueError(f"Unexpected capture layout at {mark}")
            motion_frames += 1
        if not motion_frames or display_sets != register_sets:
            raise ValueError("Incomplete motion or GPU/IPU display-buffer match")
        result["gpu_correlation"] = {"trace_sha256":routes["trace_sha256"],
            "gpu_address_base":hex(base), "matching_motion_stages":motion_frames,
            "matched_framebuffers":routes["matched_framebuffers"],
            "matching_display_buffers":{i:[hex(a) for a in sorted(v)] for i,v in display_sets.items()}}
    args.report.write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    main()
