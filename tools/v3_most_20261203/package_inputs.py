"""Select one named, chunked image from an existing private HU update package.

Read-only source access. Outputs are private analysis copies; nothing is sent
to a vehicle. Contiguous offsets and matching metadata/data IDs are required.
"""
import argparse
import hashlib
import json
import mmap
import re
import struct
from pathlib import Path


def extract(source, name, destination):
    assert source.resolve() != destination.resolve(), 'Output must not replace source'
    rows, parts = [], {}
    with source.open('rb') as handle:
        with mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as image:
            pattern = rb'Name=' + re.escape(name.encode()) + rb';[\x20-\x7e]+'
            for match in re.finditer(pattern, image):
                metadata = match.group().decode('ascii')
                header = match.end()
                assert image[match.start()-9] == 2 and image[header] == 4
                assert image[match.start()-8:match.start()-6] == image[header+1:header+3]
                assert struct.unpack_from('<I', image, match.start()-6)[0] == len(match.group())
                size = struct.unpack_from('<I', image, header+3)[0]
                offset = int(re.search(r';Offset=([0-9A-Fa-f]+);', metadata).group(1), 16)
                payload = image[header+9:header+9+size]
                assert len(payload) == size and offset not in parts
                parts[offset] = payload
                rows.append(dict(metadata=metadata, record=hex(match.start()),
                                 payload=hex(header+9), size=size, offset=offset,
                                 sha256=hashlib.sha256(payload).hexdigest()))
            assert parts, 'No matching image records'
            source_hash = hashlib.sha256(image).hexdigest()
            source_size = len(image)
    position = 0
    for offset, data in sorted(parts.items()):
        assert offset == position, 'Noncontiguous or overlapping chunks'
        position += len(data)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('wb') as handle:
        for offset, data in sorted(parts.items()):
            handle.write(data)
    report = dict(source=str(source.resolve()), source_size=source_size,
                  source_sha256=source_hash, records=rows,
                  output_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                  output_size=position)
    destination.with_suffix(destination.suffix+'.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(chunks=len(rows), bytes=position, output=str(destination))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    extract(args.package, args.name, args.out)
