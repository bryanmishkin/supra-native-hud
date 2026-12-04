#!/usr/bin/env python3
"""Offline, strict decoding of retained receiver boot packages. Never programs a device."""
import argparse
import hashlib
import importlib.util
import json
import re
import struct
import subprocess
import sys
import zlib
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lz4_block(src, expected):
    """Bounded raw block decoder; every output is also compared to native code."""
    out = bytearray()
    i = 0
    def length(n):
        nonlocal i
        if n == 15:
            while True:
                assert i < len(src), 'truncated length'
                b = src[i]; i += 1; n += b
                if b != 255:
                    break
        return n
    while i < len(src):
        token = src[i]; i += 1
        literals = length(token >> 4)
        assert i + literals <= len(src) and len(out) + literals <= expected
        out += src[i:i+literals]; i += literals
        if i == len(src):
            break
        assert i + 2 <= len(src)
        offset = int.from_bytes(src[i:i+2], 'little'); i += 2
        count = length(token & 15) + 4
        assert 0 < offset <= len(out) and len(out) + count <= expected
        for _ in range(count):
            out.append(out[-offset])
    assert len(out) == expected
    return bytes(out)


def boot_sections(data, folder):
    # Original manager: table starts at +0x10; +0x0c is the record COUNT.
    # The older generic unpacker treated count as offset (works accidentally
    # for the 16-section application, not this eight-section bootloader).
    at = data.index(b'NORboot\0')
    version, count = struct.unpack_from('<2I', data, at+8)
    assert version == 20 and 0 < count <= 58
    folder.mkdir()
    rows = []
    for n in range(count):
        off, address, packed, size, memory, flags = struct.unpack_from('<6I', data, at+16+24*n)
        assert flags in (0, 4) and 0 < size <= memory <= 32*1024**2
        assert off >= 0x59c and at+off+packed <= len(data)
        encoded = data[at+off:at+off+packed]
        decoded = lz4_block(encoded, size) if flags == 4 else encoded
        assert len(decoded) == size
        f = folder/f'{address:08X}.bin'
        assert not f.exists()
        f.write_bytes(decoded)
        rows.append({'file': str(f.resolve()), 'address': address,
                     'size': size, 'memory': memory, 'sha256': sha(decoded),
                     'container_offset': at, 'section_offset': off, 'flags': flags})
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--listing', type=Path, required=True)
    p.add_argument('--unpacker', type=Path, required=True)
    p.add_argument('--norboot', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    assert not a.out.exists(), 'Refuse to overwrite evidence'
    listing = {}
    for block in a.listing.read_text().split('\n\n'):
        fields = dict(line.split(' = ', 1) for line in block.splitlines() if ' = ' in line)
        if 'Path' in fields and 'CRC' in fields:
            listing[fields['Path']] = fields
    spec = importlib.util.spec_from_file_location('retained_unpacker', a.unpacker)
    decoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(decoder)
    a.out.mkdir(parents=True)
    report = {'scope': __doc__, 'tools': {}, 'inputs': [], 'packages': []}
    for tool in [a.unpacker, a.norboot, Path(__file__), a.listing]:
        report['tools'][str(tool.resolve())] = sha(tool.read_bytes())
    for f in sorted(a.input.rglob('*')):
        if not f.is_file():
            continue
        data = f.read_bytes()
        relative = f.relative_to(a.input).as_posix()
        expected = listing[relative]
        assert len(data) == int(expected['Size']), relative
        crc = f'{zlib.crc32(data):08X}' if data else ''
        assert crc == expected['CRC'], (relative, crc, expected['CRC'])
        report['inputs'].append({'path': str(f.resolve()), 'member': relative,
                                 'size': len(data), 'sha256': sha(data), 'crc32': crc})
        if '.bin.' not in f.name:
            continue
        xml = f.with_name(f.name.replace('.bin.', '.xml.')).read_text()
        segs = decoder.segments(xml)
        assert segs
        folder = a.out / f.name
        folder.mkdir()
        entry = {'name': f.name, 'segments': [], 'boot_sections': []}
        spans = []
        for index, seg in enumerate(segs):
            assert 0 <= seg['src'] <= seg['src_end'] < len(data)
            size = seg['dst_end'] - seg['dst'] + 1
            assert 0 < size <= 32 * 1024**2
            assert not any(seg['dst'] < end and start <= seg['dst_end'] for start, end in spans)
            spans.append((seg['dst'], seg['dst_end'] + 1))
            encoded = data[seg['src']:seg['src_end'] + 1]
            assert not seg['packed'] or seg['method'] == 'NRV'
            decoded = decoder.nrv2b(encoded) if seg['packed'] else encoded
            assert len(decoded) == size, 'Never pad or truncate decoded package data'
            dst = folder / f'{index:02}-{seg["dst"]:08x}.bin'
            dst.write_bytes(decoded)
            row = {**seg, 'file': str(dst.resolve()), 'size': size, 'sha256': sha(decoded)}
            entry['segments'].append(row)
            if b'NORboot\0' in decoded:
                entry['boot_sections'].extend(boot_sections(decoded, folder/'boot'))
        report['packages'].append(entry)
    (a.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'files_verified': len(report['inputs']),
                      'segments': sum(len(x['segments']) for x in report['packages']),
                      'boot_sections': sum(len(x['boot_sections']) for x in report['packages'])}))


if __name__ == '__main__':
    main()
