#!/usr/bin/env python3
"""Audit saved startup observations; never connects to any emulator or vehicle."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pcap_counts(path):
    raw = path.read_bytes()
    assert raw[:4] == b'\xd4\xc3\xb2\xa1'
    assert len(raw) >= 24 and struct.unpack_from('<I', raw, 20)[0] == 1
    pos, count, udp, dhcp = 24, 0, [], 0
    while pos < len(raw):
        assert pos+16 <= len(raw)
        sec, usec, size, original = struct.unpack_from('<4I', raw, pos)
        pos += 16
        assert 14 <= size <= original and pos+size <= len(raw)
        frame = raw[pos:pos+size]
        pos += size
        count += 1
        if frame[12:14] == b'\x08\x00' and len(frame) >= 34 and frame[23] == 17:
            ip_header = (frame[14] & 15)*4
            assert ip_header >= 20 and len(frame) >= 14+ip_header+8
            source, dest, length, checksum = struct.unpack_from('>4H', frame, 14+ip_header)
            udp.append({'source': source, 'destination': dest, 'length': length})
            dhcp += source == 68 and dest == 67
    return {'sha256': sha(raw), 'packets': count, 'udp_headers': udp,
            'dhcp_client_packets': dhcp,
            'scope': 'Passive emulator Ethernet output; no program admission or listening-port proof'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    native = json.loads((args.evidence/'native-d/report.json').read_text())
    assert native['passed'] and native['inputs_unchanged'] and len(native['cases']) == 7
    report = {'native_cases': len(native['cases']), 'runs': {},
              'physical_board_id_verified': False, 'external_program_admission_demonstrated': False,
              'v3_activation_demonstrated': False}
    for name in ('release-layout0', 'release-layout4', 'release-gipc-property'):
        run = args.evidence/name
        manifest = json.loads((run/'manifest.json').read_text())
        result = json.loads((run/'result.json').read_text())
        snap = json.loads((run/'snapshot.json').read_text())
        assert sha((run/'source.py').read_bytes()) == manifest['source_sha256']
        assert result['passed'] and result['inputs_unchanged'] and result['only_owned_process_stopped']
        sections = manifest['inputs']
        lo, hi = min(s['address'] for s in sections), max(s['address']+s['size'] for s in sections)
        original = bytearray(hi-lo)
        for section in sections:
            b = Path(section['file']).read_bytes()
            assert sha(b) == section['sha256']
            original[section['address']-lo:section['address']-lo+len(b)] = b
        image = (run/'image.bin').read_bytes()
        assert sha(image) == manifest['image_sha256'] and len(image) == len(original)
        edits = [(i, a, b) for i, (a, b) in enumerate(zip(original, image)) if a != b]
        assert edits == [(0x134593, 0x0a, 0xea)], edits
        console = (run/'serial0.txt').read_text()
        assert 'INDRT2 v2.0.47' in console
        if name == 'release-layout0':
            same_name = [e for e in snap['events'] if e.get('name') == 'PNOR-Flash']
            assert [e['return'] for e in same_name] == ['0x0', '0x79']
            assert 'Failed: Missing System Resources' in console
        else:
            assert snap['memory']['0x4319f088'] == '04000000'
            assert 'Unable to register system MemoryRegion' not in console
            for label in ('System Resources', 'Driver Debug Stack', 'TCP/IP'):
                assert any(line.strip().startswith(label+'.') and line.endswith('Success') for line in console.splitlines())
        if name == 'release-layout4':
            assert [(e['pc'], e['return']) for e in snap['events']] == [('0x40817b34', '0x0'), ('0x40817c3c', '0x0')]
        if name == 'release-gipc-property':
            assert [(e['pc'], e['return']) for e in snap['events']] == [('0x4081f5aa', '0x0'), ('0x4081f5b4', '0x1'), ('0x4081f65c', '0x1')]
        packets = pcap_counts(run/'ethernet.pcap')
        if name != 'release-layout0':
            assert packets['dhcp_client_packets'] > 0
        report['runs'][name] = {'events': snap['events'], 'only_image_edit': edits,
                               'pcap': packets, 'source_sha256': manifest['source_sha256']}
    report['passed'] = True
    with args.out.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps({'passed': True, 'native_groups': 7, 'startup_runs': 3,
                      'external_admission': False, 'v3_activation': False}))


if __name__ == '__main__':
    main()
