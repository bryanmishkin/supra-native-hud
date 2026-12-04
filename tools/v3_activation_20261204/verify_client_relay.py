#!/usr/bin/env python3
"""Audit actual QEMU relay evidence plus disclosed host-only framing controls."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import socket
import struct
import tempfile
import time

from agent_udp_relay import Relay, packet, checked_udp, checksum, HOST_IP, TARGET_IP, HOST_MAC
from boot_agent_probe import dhcp_reply
from verify_agent_inquiry import pcap_records
from verify_boot_agent import KERNEL_SHA


def sha(b):
    return hashlib.sha256(b).hexdigest()


def controls():
    results = []
    mac = bytes.fromhex('020000000002')
    raw = packet(mac, b'\0\x80\xffcontrol', 41000)
    assert checked_udp(raw) == (41000, 2220, HOST_IP, TARGET_IP, b'\0\x80\xffcontrol')
    assert len(checked_udp(packet(mac, bytes(1472), 41000))[4]) == 1472
    for invalid in (b'', bytes(1473)):
        try:
            packet(mac, invalid, 41000)
        except ValueError:
            pass
        else:
            raise AssertionError('Payload bounds not enforced')
    for offset in (24, 38, 42):
        bad = bytearray(raw); bad[offset] ^= 1
        assert checked_udp(bad) is None
    assert checked_udp(raw[:40]) is None
    bad = bytearray(raw); bad[20:22] = b'\x20\x00'; bad[24:26] = b'\0\0'
    bad[24:26] = struct.pack('!H', checksum(bad[14:34]))
    assert checked_udp(bad) is None
    results.append('opaque payload, maximum length, checksum, truncation and fragment rejection')

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as peer:
            peer.bind(('127.0.0.1', 0)); peer.settimeout(1)
            relay = Relay(0, peer.getsockname()[1], out)
            # Host fixture only: native address publication is checked separately
            # against the saved real boot and complete DHCP/ARP records.
            relay.mac = mac; relay.ready.set()
            relay.start()
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                    client.bind(('127.0.0.1', 0)); client.settimeout(1)
                    for value in (b'first\0', b'second\xff'):
                        client.sendto(value, relay.endpoint)
                        received, eth_endpoint = peer.recvfrom(65536)
                        assert checked_udp(received)[4] == value
                        # Distinct modeled reply with deliberately omitted IPv4 UDP checksum.
                        response = bytearray(received)
                        response[:12] = HOST_MAC+mac
                        response[26:34] = TARGET_IP+HOST_IP
                        response[34:38] = struct.pack('!HH', 2220, client.getsockname()[1])
                        response[40:42] = b'\0\0'
                        peer.sendto(response, eth_endpoint)
                        reply, address = client.recvfrom(65536)
                        assert reply == value and address == relay.endpoint
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as other:
                        other.bind(('127.0.0.1', 0))
                        other.sendto(b'other', relay.endpoint)
                        other.sendto(b'foreign', relay.eth.getsockname())
                    client.sendto(bytes(1473), relay.endpoint)
                    deadline = time.monotonic()+1
                    while relay.counts['rejected_client'] < 2 and time.monotonic() < deadline:
                        time.sleep(.01)
                    assert relay.counts['rejected_client'] == 2
                    assert relay.counts['rejected_peer'] == 1
            finally:
                result = relay.finish()
            assert result['error'] is None and result['sockets_closed']
            assert result['counts']['client_to_receiver'] == result['counts']['receiver_to_client'] == 2
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as replacement:
                replacement.bind(tuple(result['endpoint']))
            results.append('real host sockets: distinct payloads, pinned client, foreign peer, size bound and cleanup')

    with tempfile.TemporaryDirectory() as tmp:
        relay = Relay(0, 9, Path(tmp), seconds=.1)
        relay.start(); assert relay.done.wait(1)
        result = relay.finish()
        assert result['stop_reason'] == 'duration-limit' and result['sockets_closed']
        assert not relay.ready.is_set()
        results.append('whole relay deadline without native readiness')

    with tempfile.TemporaryDirectory() as tmp:
        relay = Relay(0, 9, Path(tmp), byte_limit=4)
        relay.mac = mac; relay.ready.set()
        relay.from_client(b'help\n', ('127.0.0.1', 41000))
        result = relay.finish()
        assert result['counts']['evidence_limit'] == 1
        assert result['counts']['client_to_receiver'] == 0 and not result['events']
        results.append('evidence budget stops forwarding before unrecorded input')

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp); existing = out/'0000-client-input.bin'; existing.write_bytes(b'old')
        relay = Relay(0, 9, out)
        try:
            relay.record('client-input', b'new')
        except FileExistsError:
            assert existing.read_bytes() == b'old'
        else:
            raise AssertionError('Overwrote evidence')
        finally:
            relay.finish()
        results.append('refuses evidence overwrite')
    return results


def audit(run):
    manifest = json.loads((run/'manifest.json').read_text())
    result = json.loads((run/'result.json').read_text())
    relay = json.loads((run/'relay.json').read_text())
    snapshot = json.loads((run/'snapshot.json').read_text())
    ready = json.loads((run/'relay-ready.json').read_text())
    assert result['passed'] and result['inputs_unchanged'] and result['only_owned_process_stopped']
    assert relay['error'] is None and relay['sockets_closed']
    assert not relay['rtserv2_handshake_tested'] and not relay['application_loading_tested']
    assert len(manifest['inputs']) == 8 and manifest['inputs'][0]['sha256'] == KERNEL_SHA
    lo = min(x['address'] for x in manifest['inputs'])
    hi = max(x['address']+x['size'] for x in manifest['inputs'])
    expected = bytearray(hi-lo)
    for part in manifest['inputs']:
        raw = Path(part['file']).read_bytes()
        assert len(raw) == part['size'] and sha(raw) == part['sha256']
        expected[part['address']-lo:part['address']-lo+len(raw)] = raw
    assert len(manifest['edits']) == 1
    edit = manifest['edits'][0]
    assert (edit['address'], edit['offset'], edit['before'], edit['after']) == ('0x40934593', '0x134593', '0a', 'ea')
    assert expected[0x134593] == 0x0a; expected[0x134593] = 0xea
    assert expected == (run/'image.bin').read_bytes() and sha(expected) == manifest['image_sha256']
    for key, name in [('source_sha256', 'source.py'), ('agent_udp_relay.py_sha256', 'agent_udp_relay.py'),
                      ('boot_agent_probe.py_sha256', 'boot_agent_probe.py')]:
        assert sha((run/name).read_bytes()) == manifest[key]
    assert snapshot['read_only_observer'] and len(snapshot['events']) == 2
    assert all(e['expected_pc'] == e['pc'] for e in snapshot['events'])
    assert snapshot['events'][-1]['return'] == '0x0'
    frames = pcap_records(run/'ethernet.pcap')
    remaining = collections.Counter(frames)
    pairs = collections.defaultdict(list)
    previous = -1
    requests, leases, arp_times = [], [], []
    for event in relay['events']:
        assert previous <= event['elapsed']; previous = event['elapsed']
        raw = (run/event['file']).read_bytes()
        assert len(raw) == event['bytes'] and sha(raw) == event['sha256']
        kind = event['direction']; pairs[kind].append(raw)
        if kind not in ('client-input', 'client-output'):
            assert remaining[raw] > 0, kind
            remaining[raw] -= 1
        if kind == 'receiver-input':
            reply = dhcp_reply(raw)
            if reply:
                requests.append(reply)
            if len(raw) >= 42 and raw[12:22] == bytes.fromhex('08060001080006040001') and raw[28:32] == TARGET_IP:
                arp_times.append(event['elapsed'])
        if kind == 'modeled-dhcp-reply':
            assert raw in requests; leases.append(raw)
    assert len(leases) == 2 and requests == leases and relay['dhcp_responses'] == 2
    assert arp_times and ready['elapsed'] >= min(arp_times)+.99
    incoming, outgoing = pairs['client-input'], pairs['client-output']
    transmitted = pairs['relay-to-receiver']
    assert len(incoming) == len(transmitted) == 2 and len(outgoing) >= 2
    assert incoming == [b'help\n', b'help \n']
    assert [checked_udp(x)[4] for x in transmitted] == incoming
    expected_reply = b'INDRT2 protocol required. Use rtserv2 to connect!\nConnection is currently available.\n'
    assert all(x == expected_reply for x in outgoing)
    client_port = checked_udp(transmitted[0])[0]
    native = [checked_udp(x) for x in pairs['receiver-input']]
    native = [x for x in native if x and x[:4] == (2220, client_port, TARGET_IP, HOST_IP)]
    assert [x[4] for x in native] == outgoing
    assert [bytes.fromhex(q['request_hex']) for q in result['relay_control']] == incoming
    assert [bytes.fromhex(r['reply_hex']) for q in result['relay_control'] for r in q['replies']] == outgoing
    # Preserve capture order, not merely membership. The legacy response has no
    # request ID, so this is a serialized transport control, not an INDRT2 session.
    windows, current = [], None
    for raw in frames:
        fields = checked_udp(raw)
        if fields and fields[:2] == (client_port, 2220):
            current = {'payload_hex': fields[4].hex(), 'responses': 0}; windows.append(current)
        elif fields and fields[:2] == (2220, client_port):
            assert current is not None
            current['responses'] += 1
    assert [bytes.fromhex(w['payload_hex']) for w in windows] == incoming
    assert all(w['responses'] >= 1 for w in windows)
    assert relay['counts']['client_to_receiver'] == 2
    assert relay['counts']['receiver_to_client'] == len(outgoing)
    assert not relay['counts']['evidence_limit'] and not relay['counts']['rejected_client']
    return {'matched_client_requests': 2, 'native_agent_replies': len(outgoing), 'serialized_windows': windows,
            'pcap_records': len(frames), 'modeled_dhcp_replies': len(leases),
            'native_readiness_seconds': ready['elapsed'], 'all_original_input_hashes_match': True,
            'only_disclosed_cache_edit': True, 'source_identities_verified': True,
            'rtserv2_handshake': 'not tested; licensed client unavailable',
            'application_load_start': 'not tested'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    with args.out.open('x') as output:
        report = {'passed': False, 'source_sha256': sha(Path(__file__).read_bytes())}
        try:
            report['native_relay_evidence'] = audit(args.run)
            report['host_only_controls'] = controls()
            report['passed'] = True
        finally:
            json.dump(report, output, indent=2); output.write('\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
