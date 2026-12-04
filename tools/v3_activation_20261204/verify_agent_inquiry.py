#!/usr/bin/env python3
"""Verify saved external inquiry evidence and original driver selection.

No network access. Native fixtures classify printable inquiries and execute the
actual descriptor admission helpers against original descriptors. They neither
construct a replacement owner nor enable a transport. Saved full-boot evidence
must separately show the actual FEC owner receiving the exact external frame.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import struct

from boot_agent_probe import checksum, dhcp_reply, udp_fields, udp_frame
from verify_boot_agent import Fixture, SCRATCH, KERNEL_SHA, word, string


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pcap_records(path):
    data = path.read_bytes()
    assert data[:4] == bytes.fromhex('d4c3b2a1')
    assert struct.unpack_from('<I', data, 20)[0] == 1
    offset, frames = 24, []
    while offset < len(data):
        assert len(data)-offset >= 16
        sec, usec, captured, original = struct.unpack_from('<4I', data, offset)
        assert captured == original and captured <= 65536 and usec < 1000000
        offset += 16
        assert len(data)-offset >= captured
        frames.append(data[offset:offset+captured])
        offset += captured
    return frames


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--expect', choices=('unavailable', 'available'), default='unavailable')
    args = ap.parse_args()
    # Reserve evidence output before work; never replace an earlier result.
    with args.out.open('x') as output:
        report = {'scope': __doc__, 'source_sha256': sha(Path(__file__).read_bytes()), 'passed': False}
        try:
            run = args.run
            manifest = json.loads((run/'manifest.json').read_text())
            result = json.loads((run/'result.json').read_text())
            snapshot = json.loads((run/'snapshot.json').read_text())
            inquiry = json.loads((run/'inquiry.json').read_text())
            assert manifest['inputs'][0]['sha256'] == KERNEL_SHA
            lo = min(s['address'] for s in manifest['inputs'])
            hi = max(s['address']+s['size'] for s in manifest['inputs'])
            original_image = bytearray(hi-lo)
            for section in manifest['inputs']:
                data = Path(section['file']).read_bytes()
                assert len(data) == section['size'] and sha(data) == section['sha256']
                original_image[section['address']-lo:section['address']-lo+len(data)] = data
            assert len(manifest['edits']) == 1
            edit = manifest['edits'][0]
            assert (edit['address'], edit['offset'], edit['before'], edit['after']) == ('0x40934593', '0x134593', '0a', 'ea')
            assert original_image[0x134593] == 0x0a
            original_image[0x134593] = 0xea
            assert original_image == (run/'image.bin').read_bytes()
            assert sha(original_image) == manifest['image_sha256']
            for key, name in [('source_sha256', 'source.py'), ('inquiry_source_sha256', 'probe-source.py')]:
                assert sha((run/name).read_bytes()) == manifest[key]
            assert result['passed'] and result['inputs_unchanged'] and result['only_owned_process_stopped']
            available = args.expect == 'available'
            assert inquiry['error'] is None
            assert inquiry['reply']['kind'] == ('native-agent-udp' if available else 'icmp-port-unreachable')
            assert bool(inquiry.get('dhcp_model')) == available
            assert snapshot['read_only_observer']
            selected = next(e for e in snapshot['events'] if e.get('is_inquiry'))
            assert selected['pc'] == '0x40818c52' and selected['owner'] == '0x431eb600'
            raw = bytes.fromhex(selected['frame_prefix'])
            parsed = udp_fields(raw)
            assert parsed[:2] == (40000, 2220) and parsed[4] == b'help\n'
            assert len(raw) == 64  # Device includes its four-byte Ethernet CRC.
            assert checksum(raw[14:34]) == 0
            state, index, mac_pointer, address = struct.unpack('<4I', bytes.fromhex(selected['owner_configuration']))
            expected_address = 0xc0000202 if available else 0
            assert state == 2 and index == 0 and address == expected_address
            port, selected_index = struct.unpack('<2I', bytes.fromhex(snapshot['memory']['0x4096a324']))
            assert port == 2220 and selected_index == index
            descriptors = bytes.fromhex(snapshot['memory']['0x43225f80'])
            assert struct.unpack_from('<I', descriptors)[0] == 1
            assert struct.unpack_from('<I', descriptors, 4)[0] == 2
            packets = pcap_records(run/'ethernet.pcap')
            packet_counts = collections.Counter(packets)
            host, errors, udp_replies, lease_replies, expected_lease_replies = [], [], [], [], []
            for event in inquiry['events']:
                data = (run/event['file']).read_bytes()
                assert len(data) == event['bytes'] and sha(data) == event['sha256']
                assert packet_counts[data] > 0
                if event['direction'] == 'host-to-receiver':
                    assert data == udp_frame(data[:6], data[30:34], data[26:30])
                    assert data[26:30] == (bytes.fromhex('c0000201') if available else bytes.fromhex('a9fe0101'))
                    host.append(data)
                if available and event['direction'] == 'receiver-to-host':
                    response = dhcp_reply(data)
                    if response:
                        expected_lease_replies.append(response)
                if event['direction'] == 'modeled-dhcp-reply':
                    assert available and data in expected_lease_replies
                    assert checksum(data[14:34]) == 0
                    lease_replies.append(data)
                if data[12:14] == b'\x08\x00' and len(data) >= 70 and data[23] == 1:
                    if data[34:36] == b'\x03\x03':
                        assert checksum(data[14:34]) == 0 and checksum(data[34:70]) == 0
                        assert data[42:70] in [x[14:42] for x in host]
                        errors.append(data)
                fields = udp_fields(data)
                if fields and fields[:2] == (2220, 40000):
                    assert checksum(data[14:34]) == 0
                    length = int.from_bytes(data[38:40], 'big')
                    # IPv4 permits UDP checksum omission; the native agent uses zero.
                    if data[40:42] != b'\x00\x00':
                        assert checksum(data[26:34]+b'\x00\x11'+struct.pack('!H', length)+data[34:34+length]) == 0
                    udp_replies.append(data)
            assert host
            if available:
                assert len(lease_replies) == 2 and lease_replies == expected_lease_replies
                assert not errors and len(udp_replies) == 1
                reply = udp_fields(udp_replies[0])
                expected = b'INDRT2 protocol required. Use rtserv2 to connect!\nConnection is currently available.\n'
                assert reply[2:] == (bytes.fromhex('c0000202'), bytes.fromhex('c0000201'), expected)
                assert inquiry['reply']['payload_hex'] == expected.hex()
                assert expected.splitlines(keepends=True)[0] in original_image
                assert expected.splitlines(keepends=True)[1] in original_image
                request = next(p for p in packets if dhcp_reply(p))
                bad_cookie = bytearray(request); bad_cookie[42+236] ^= 1
                assert dhcp_reply(bad_cookie) is None
                bad_length = bytearray(request); bad_length[42+241] = 255
                assert dhcp_reply(bad_length) is None
                bad_client = bytearray(request); bad_client[42+28] ^= 1
                assert dhcp_reply(bad_client) is None
                assert dhcp_reply(request[:-1]) is None
                report['dhcp_parser_controls'] = 4
                report['native_udp_checksum_omitted'] = udp_replies[0][40:42] == b'\x00\x00'
                config = bytes.fromhex(snapshot['memory']['0x4096a42c'])
                assert struct.unpack_from('<I', config, 8)[0] == address
            else:
                assert errors and not udp_replies and not lease_replies
            assert raw[:60] in host
            report['external_observation'] = {'native_callback': selected['pc'], 'owner': selected['owner'],
                'received_exact_frame': True, 'configured_port': port, 'selected_interface': index,
                'development_address': address, 'queries': len(host), 'icmp_rejections': len(errors),
                'agent_udp_replies': len(udp_replies), 'pcap_records': len(packets),
                'modeled_dhcp_replies': len(lease_replies), 'availability': args.expect}
            property_events = [e for e in snapshot['events'] if e.get('property_id') == '0x78']
            if property_events:
                assert len(property_events) == 1
                prop = property_events[0]
                assert (prop['property_owner'], prop['property_callback']) == ('0x433daa18', '0x408537a9')
                assert struct.unpack_from('<I', bytes.fromhex(prop['property_owner_prefix']), 0x14)[0] == 0x408537a9
                result_event = next(e for e in snapshot['events'] if e['pc'] == '0x4081b5fc')
                assert result_event['return'] == '0x0' and result_event['original_address_property'] == '00000000'
                report['native_configuration_owner'] = prop
            publications = [e for e in snapshot['events'] if 'address_value' in e]
            if publications:
                assert available and len(publications) == 1
                pub = publications[0]
                assert pub['pc'] == '0x40906e98' and pub['interface_index'] == 0
                assert int.from_bytes(bytes.fromhex(pub['address_value']), 'little') == address
                report['native_address_publication'] = pub
            cases = []
            for entry, descriptor, name_offset, expected_name, expected in (
                    (0x4081b7c0, 0x4096a32c, 4, 'VirtualDebug', 0x5c),
                    (0x4081b7c0, 0x40974fd8, 4, 'StandardIODevice', 0x5c),
                    (0x4081b9d4, 0x4096a330, 0x94, 'VirtualDebugV2', 0x5c),
                    (0x4081b9d4, 0x409711c0, 0x94, 'FEC', 0)):
                fixture = Fixture(manifest['inputs'])
                status = fixture.call(entry, descriptor, arg1=SCRATCH)
                name = string(fixture.u, word(fixture.u, SCRATCH+name_offset))
                assert (status, name) == (expected, expected_name)
                cases.append({'entry': hex(entry), 'descriptor': hex(descriptor), 'name': name,
                              'return': hex(status), 'modeled_callees': []})
            for payload, expected in ((b'help\n', 1), (b'\xff\xff\xff\xff', 0), (b'', 0)):
                fixture = Fixture(manifest['inputs'])
                fixture.u.mem_write(SCRATCH, payload or b'\0')
                status = fixture.call(0x4080a2a8, SCRATCH, arg1=len(payload), arg2=2)
                assert status == expected
                cases.append({'entry': '0x4080a2a8', 'payload_hex': payload.hex(), 'return': status})
            for prop, expected in ((0x78, 0), (0x05000078, 0x97)):
                fixture = Fixture(manifest['inputs'])
                # Original configuration bytes, not a substituted address or owner.
                status = fixture.call(0x408537a8, arg1=prop, arg2=SCRATCH)
                assert status == expected and word(fixture.u, SCRATCH) == 0
                cases.append({'entry': '0x408537a8', 'property': hex(prop),
                              'return': hex(status), 'value': 0, 'modeled_callees': []})
            # The captured inquiry must also obey local parser bounds.
            sample = host[0]
            assert udp_fields(sample[:40]) is None
            malformed = bytearray(sample); malformed[38:40] = b'\xff\xff'
            assert udp_fields(malformed) is None
            fragmented = bytearray(sample); fragmented[20:22] = b'\x20\x00'
            assert udp_fields(fragmented) is None
            report.update(passed=True, native_cases=cases, parser_controls=3,
                          external_program_admission_demonstrated=False, v3_activation_demonstrated=False)
        finally:
            json.dump(report, output, indent=2)
            output.write('\n')
    print(json.dumps({'passed': report['passed'], 'native_cases': len(report['native_cases']),
                      'observation': report['external_observation']}))


if __name__ == '__main__':
    main()
