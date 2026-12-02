"""Inventory sampler dimensions at draw time in a retained HMIEmu GPU command stream."""
import argparse
import collections
import hashlib
import json
import struct
from pathlib import Path


def inspect(directory):
    chunks = sorted(directory.glob("*.chk"))
    expected = [f"{i:08d}.chk" for i in range(1, len(chunks) + 1)]
    if not chunks or [p.name for p in chunks] != expected:
        raise ValueError(f"Missing or nonconsecutive chunks in {directory}")
    data = b"".join(chunk.read_bytes() for chunk in chunks)
    counts = collections.Counter()
    states = {}
    textures = set()
    offset = 0
    while offset + 9 <= len(data):
        kind, address, count = struct.unpack_from("<cII", data, offset)
        count &= 0x7fffffff
        start = offset + 9
        offset = start + count * (1 if kind == b"M" else 4)
        if offset > len(data):
            raise ValueError(f"Truncated record at {start - 9}")
        counts[kind.decode()] += 1
        if kind == b"S":
            values = struct.unpack_from(f"<{count}I", data, start)
            states.update(zip(range(address, address + count), values))
        elif kind == b"D":
            for index in range(12):
                config = states.get(0x800 + index, 0)
                size = states.get(0x810 + index, 0)
                if (config & 7) and size:
                    textures.add((size & 65535, size >> 16))
        elif kind != b"M":
            raise ValueError(f"Unknown GPU record {kind}")
    return dict(directory=directory.name, sha256=hashlib.sha256(data).hexdigest(),
                records=counts, chunk_count=len(chunks), trailing_bytes=len(data) - offset,
                sampler_sizes=sorted(textures), has_864_by_480=(864, 480) in textures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    print(json.dumps([inspect(d) for d in parser.parse_args().directories], indent=2))
