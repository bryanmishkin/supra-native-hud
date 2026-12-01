#!/usr/bin/env python3
"""Locate exact sink-state pointer literals offline; not a reachability proof."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'


def audit(directory):
    image = directory / '5ffc-49800000.bin'
    code = image.read_bytes()
    if hashlib.sha256(code).hexdigest() != SHA:
        raise ValueError('Requires exact 008 main image')
    cell = 0x51b55c + 4 * 0x1ee
    state = struct.unpack_from('<I', code, cell - 0x10000)[0]
    size = struct.unpack_from('<H', code, 0x51cb5c + 2 * 0x1ee - 0x10000)[0]
    assert state == 0x2392455 and size == 1
    rows = []
    for path in sorted(directory.glob('5ffc-*.bin')):
        if 'flash' in path.name:
            continue
        data = path.read_bytes()
        hits = {}
        for name, value in [('state', state), ('table_cell', cell),
                            ('table', 0x51b55c)]:
            needle, positions, start = struct.pack('<I', value), [], 0
            while (offset := data.find(needle, start)) >= 0:
                positions.append(hex(offset))
                start = offset + 1
            if positions:
                hits[name] = positions
        rows.append(dict(file=path.name, bytes=len(data),
                         sha256=hashlib.sha256(data).hexdigest(),
                         file_offset_hits=hits))
    return dict(event='0x1ee', state_address=hex(state), state_bytes=size,
                table_cell=hex(cell), regions=rows, car_ready=False,
                limits='Exact four-byte literals at every byte offset only. '
                'Does not exclude computed addresses, propagated pointers, '
                'indirect writers or an undiscovered external interface. '
                'No firmware modification, native invocation or vehicle I/O.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoded', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.decoded)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print('Audited', len(result['regions']), 'regions; external selection remains unproved.')
