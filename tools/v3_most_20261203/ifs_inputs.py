"""Inventory an expanded private QNX IFS and copy explicitly selected files.

No execution or vehicle I/O. Source is read-only; symlinks are inventoried as
directory entries but never followed. Run normalize-qnx-ifs.py first for LZO.
"""
import argparse
import fnmatch
import hashlib
import json
import struct
from pathlib import Path, PurePosixPath


def extract(source, out, members):
    data = source.read_bytes()
    assert data[:4] == b'\xeb\x7e\xff\0'
    assert not data[6] & 0x1c, 'Expand the compressed IFS first'
    fs, length = struct.unpack_from('<I', data, 0x20)[0], struct.unpack_from('<I', data, 0x2c)[0]
    assert fs + length <= len(data) and data[fs:fs+7] == b'imagefs'
    position = fs + struct.unpack_from('<I', data, fs+16)[0]
    rows = []
    selected_files = []
    while True:
        assert position+24 <= fs+length
        size, _, inode, mode, uid, gid, mtime = struct.unpack_from('<HHIIIII', data, position)
        if not size:
            break
        assert size >= 24 and position+size <= fs+length
        if mode & 0xf000 == 0x8000:
            assert size >= 33
            offset, count = struct.unpack_from('<II', data, position+24)
            assert offset+count <= length
            name = data[position+32:position+size].split(b'\0', 1)[0].decode()
            path = PurePosixPath(name)
            assert not path.is_absolute() and '..' not in path.parts
            content = data[fs+offset:fs+offset+count]
            selected = any(fnmatch.fnmatchcase(name, pattern) for pattern in members)
            rows.append(dict(name=name, size=count, offset=offset,
                             sha256=hashlib.sha256(content).hexdigest(), selected=selected))
            if selected:
                destination = out / path
                assert destination.resolve() != source.resolve(), 'Output must not replace source'
                selected_files.append((destination, content))
        position += size
    for pattern in members:
        assert any(fnmatch.fnmatchcase(row['name'], pattern) for row in rows), pattern
    assert (out/'IFS-INVENTORY.json').resolve() != source.resolve()
    for destination, content in selected_files:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
    out.mkdir(parents=True, exist_ok=True)
    report = dict(source=str(source.resolve()), source_sha256=hashlib.sha256(data).hexdigest(),
                  imagefs_size=length, members=members, files=rows)
    (out/'IFS-INVENTORY.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(inventoried=len(rows), selected=sum(row['selected'] for row in rows), out=str(out))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--member', action='append', default=[])
    args = parser.parse_args()
    extract(args.source, args.out, args.member)
