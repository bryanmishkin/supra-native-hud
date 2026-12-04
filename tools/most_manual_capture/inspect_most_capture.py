#!/usr/bin/env python3
"""Offline validation of the bounded veom0 recorder; no network or target actions.

CLI exit 0 means recording_complete, including a valid quiet recording. Traffic
and direction findings are separate and never establish application framing.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct

FILTER = 'host 160.48.199.253 and tcp port 5555'
PEER = bytes((160, 48, 199, 253))
DEFAULTS = {'expected_seconds': 15, 'expected_byte_limit': 524288,
            'expected_reserve': 8388608, 'expected_packet_limit': 2048}
CORRECTED_SOURCE_SHA256 = '134e3ec3b8a70602a3661174d8c82c300d6aa4ea422f32252bbb594c02e66612'
DEADLINE_SOURCES = {
    'ceil_before_claim': CORRECTED_SOURCE_SHA256,
    'floor_after_claim': '2a19a0169f148bb719602456a0e9ef11f7354ae062063f8cc5458ed9dd2874ef',
}
FINAL_LINE = ('recorder reason=duration ready=1 exit=0 '
              '(missing/partial summary means incomplete evidence)')
LIMITS = [
    'A complete quiet recording does not prove the target traffic path.',
    'Traffic counts describe supplied PCAP records; completion also requires the independent exit receipt.',
    'Midstream TCP is acceptable for this runtime/path pilot. No TCP reassembly, application framing, registry interpretation or handshake-completeness assessment is performed.',
    'Payload byte counts include retransmissions and overlaps; they are observed TCP payload bytes, not unique application bytes.',
    'Requested duration does not bound loader time or an uninterruptible kernel operation; the recorder initially arms a 240-second alarm before applying its requested remaining budget.',
    'pcap_dump_close() and pcap_close() return void. Exit 0, successful readback and framing checks do not prove detection of otherwise unreported close errors.',
    'Recorded zero-drop counters are the recorder/libpcap reports, not proof against every upstream loss.',
]


def _integer(value):
    return type(value) is int and value >= 0


def _number(value):
    try:
        return type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:
        return False


def _no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def _bad_constant(value):
    raise ValueError('nonfinite JSON number: ' + value)


def _pcap(data):
    if len(data) < 24:
        raise ValueError('PCAP global header is missing or incomplete')
    endian = {b'\xd4\xc3\xb2\xa1': '<', b'\xa1\xb2\xc3\xd4': '>'}.get(data[:4])
    if endian is None:
        raise ValueError('expected classic microsecond PCAP from this recorder, not PCAPNG/nanosecond/unknown format')
    major, minor, zone, accuracy, snaplen, linktype = struct.unpack_from(endian+'HHiIII', data, 4)
    if (major, minor) != (2, 4) or linktype != 1 or snaplen != 65535:
        raise ValueError('PCAP must be version 2.4, Ethernet linktype 1, snaplen 65535')
    records, offset = [], 24
    while offset < len(data):
        if len(data)-offset < 16:
            raise ValueError('partial PCAP packet header at byte %d' % offset)
        sec, usec, caplen, original = struct.unpack_from(endian+'IIII', data, offset)
        offset += 16
        if usec >= 1000000 or caplen > snaplen or caplen > original or caplen < 14:
            raise ValueError('invalid PCAP timestamp/lengths for packet %d' % (len(records)+1))
        if caplen > len(data)-offset:
            raise ValueError('partial PCAP payload for packet %d' % (len(records)+1))
        records.append({'pcap_sec': sec, 'pcap_usec': usec, 'captured': caplen,
                        'original': original, 'data': data[offset:offset+caplen]})
        offset += caplen
    return {'version': '2.4', 'byte_order': 'little' if endian == '<' else 'big',
            'timestamp_precision': 'microseconds', 'snaplen': snaplen, 'linktype': linktype,
            'thiszone': zone, 'sigfigs': accuracy}, records


def _tcp(frame):
    """Return matching peer direction and observed payload size, without reassembly."""
    offset, kind = 14, struct.unpack_from('!H', frame, 12)[0]
    while kind in (0x8100, 0x88a8, 0x9100):
        if len(frame) < offset+4:
            raise ValueError('partial Ethernet VLAN header')
        kind = struct.unpack_from('!H', frame, offset+2)[0]
        offset += 4
    if kind != 0x0800:
        return None
    if len(frame) < offset+20:
        raise ValueError('partial IPv4 header')
    version, ihl = frame[offset] >> 4, (frame[offset] & 15)*4
    total = struct.unpack_from('!H', frame, offset+2)[0]
    if version != 4 or ihl < 20 or total < ihl or len(frame) < offset+total:
        raise ValueError('invalid/incomplete IPv4 lengths')
    if frame[offset+9] != 6:
        return None
    source, destination = frame[offset+12:offset+16], frame[offset+16:offset+20]
    if source != PEER and destination != PEER:
        return None
    fragment = struct.unpack_from('!H', frame, offset+6)[0]
    if fragment & 0x3fff:
        return {'fragmented': True}
    tcp = offset+ihl
    if total-ihl < 20:
        raise ValueError('partial TCP header')
    sport, dport = struct.unpack_from('!HH', frame, tcp)
    hlen = (frame[tcp+12] >> 4)*4
    if hlen < 20 or hlen > total-ihl:
        raise ValueError('invalid TCP header length')
    if sport != 5555 and dport != 5555:
        return None
    if source == destination == PEER:
        raise ValueError('ambiguous peer-to-itself direction')
    return {'direction': 'from_peer' if source == PEER else 'to_peer',
            'payload_bytes': total-ihl-hlen}


def inspect_capture(pcap_bytes, events_bytes, receipt):
    """Validate saved bytes and a collector receipt; never execute target code."""
    errors, warnings = [], []

    def check(condition, message):
        if not condition:
            errors.append(message)
        return condition

    if not isinstance(receipt, dict):
        receipt = {}
        errors.append('receipt must be an object')
    expected = {}
    for key, default in DEFAULTS.items():
        value = receipt.get(key)
        valid = _integer(value)
        check(valid, 'receipt.'+key+' must be an integer')
        expected[key] = value if valid else default
    seconds = expected['expected_seconds']
    budget = expected['expected_byte_limit']
    packet_limit = expected['expected_packet_limit']
    policy = receipt.get('deadline_policy')
    source_hash = receipt.get('recorder_source_sha256')
    provenance_present = 'deadline_policy' in receipt or 'recorder_source_sha256' in receipt
    provenance_matches = (type(policy) is str and type(source_hash) is str
                          and DEADLINE_SOURCES.get(policy) == source_hash)
    if provenance_present:
        check(provenance_matches, 'recorder source hash and deadline policy must be a recognized matching pair')
    corrected_deadline = provenance_matches and policy == 'ceil_before_claim'
    applied_policy = policy if provenance_matches else ('unrecognized' if provenance_present else 'legacy_default')
    limits = list(LIMITS)
    if corrected_deadline:
        limits.append('Pinned ceil_before_claim source rounds the remaining alarm up before output claiming. Its alarm deadline can extend the requested main-entry budget by less than one second; the capture loop still stops at seconds-1. The accepted summary upper bound is strictly less than seconds+1, and actual successful intervals are reported.')
    else:
        limits.append('Legacy duration rules apply. The loop stops at seconds-1; the legacy remaining alarm is rounded down after output claiming and can expire near that same boundary, so a full cleanup second is not assured. Missing provenance does not identify the historical source; supplied unknown/mismatched provenance rejects qualification.')
    check(2 <= seconds <= 240, 'expected_seconds must be 2..240')
    check(4096 <= budget <= 1024**3, 'expected_byte_limit outside recorder range')
    check(expected['expected_reserve'] <= 1024**3, 'expected_reserve outside recorder range')
    check(1 <= packet_limit <= 65536, 'expected_packet_limit outside recorder range')
    check(type(receipt.get('observed_returncode')) is int and receipt['observed_returncode'] == 0,
          'actual observed process return code is not integer zero')
    check(receipt.get('timed_out') is False, 'process outcome timed out or timeout state is unknown')
    check(receipt.get('run_marker_verified') is True, 'run marker was not verified')
    check(receipt.get('files_stable') is True, 'retrieved files were not verified stable')
    stderr = receipt.get('final_stderr')
    stderr_lines = stderr.splitlines() if isinstance(stderr, str) else []
    nonblank = [line for line in stderr_lines if line.strip()]
    terminal = [line for line in nonblank if line.startswith('recorder reason=')]
    check(len(terminal) == 1 and bool(nonblank) and nonblank[-1] == FINAL_LINE,
          'missing, duplicate or unsuccessful final recorder stderr receipt')

    pcap_bytes = bytes(pcap_bytes)
    events_bytes = bytes(events_bytes)
    check(len(pcap_bytes)+len(events_bytes) <= budget, 'combined retrieved bytes exceed the configured limit')
    header, records, pcap_valid = None, [], False
    try:
        header, records = _pcap(pcap_bytes)
        pcap_valid = True
    except (ValueError, struct.error) as exc:
        errors.append(str(exc))
    check(len(records) <= packet_limit, 'PCAP packet count exceeds the configured limit')
    truncations = sum(r['captured'] < r['original'] for r in records)
    check(truncations == 0, 'PCAP contains truncated captured packets')

    raw_lines, rows = events_bytes.splitlines(keepends=True), []
    try:
        if not raw_lines or any(not line.endswith(b'\n') or not line.strip() for line in raw_lines):
            raise ValueError('sidecar has empty/missing/partial lines')
        for line in raw_lines:
            row = json.loads(line.decode('utf-8'), object_pairs_hook=_no_duplicates,
                             parse_constant=_bad_constant)
            if not isinstance(row, dict):
                raise ValueError('sidecar rows must be objects')
            rows.append(row)
    except (ValueError, UnicodeError) as exc:
        errors.append('invalid sidecar: '+str(exc))
        rows = []
    layout_ok = (len(rows) >= 2 and rows[0].get('kind') == 'capture_start'
                 and rows[-1].get('kind') == 'capture_summary'
                 and all(r.get('kind') == 'packet' for r in rows[1:-1]))
    check(layout_ok, 'sidecar must contain one start, sequential packets and one final summary')
    start = rows[0] if layout_ok else {}
    summary = rows[-1] if layout_ok else {}
    packet_events = rows[1:-1] if layout_ok else []
    check(len(packet_events) == len(records), 'sidecar/PCAP packet counts differ')
    start_values = {'offline': False, 'interface': 'veom0', 'filter': FILTER,
                    'promiscuous': False, 'transmitted': 0, 'seconds_limit': seconds,
                    'combined_byte_limit': budget, 'free_space_reserve': expected['expected_reserve'],
                    'packet_limit': packet_limit}
    for key, value in start_values.items():
        check(type(start.get(key)) is type(value) and start.get(key) == value,
              'capture_start.'+key+' does not match the required live capture')
    summary_values = {'packets': len(records), 'pcap_bytes': len(pcap_bytes),
                      'truncated_packets': truncations, 'budget_dropped_packets': 0,
                      'kernel_stats_valid': True, 'kernel_drops': 0, 'interface_drops': 0,
                      'reason': 'duration', 'capture_ready': True, 'combined_byte_limit': budget,
                      'actual_bytes_before_summary': len(pcap_bytes)+sum(map(len, raw_lines[:-1])),
                      'transmitted': 0}
    for key, value in summary_values.items():
        check(type(summary.get(key)) is type(value) and summary.get(key) == value,
              'capture_summary.'+key+' is inconsistent or unsuccessful')

    main = start.get('main_entry_s')
    ready = start.get('monotonic_s')
    end = summary.get('monotonic_s')
    elapsed = summary.get('main_elapsed_s')
    times_ok = all(_number(t) for t in (main, ready, end, elapsed))
    check(times_ok, 'start/summary monotonic timestamps must be finite nonnegative numbers')
    capture_window = None
    if times_ok:
        check(main <= ready <= end, 'start/summary monotonic times are reversed')
        check(ready-main < seconds-1, 'capture initialization consumed the entire capture budget')
        elapsed_upper_ok = elapsed < seconds+1 if corrected_deadline else elapsed <= seconds+1e-6
        summary_upper_ok = end-main < seconds+1 if corrected_deadline else end-main <= seconds+1e-6
        check(seconds-1-1e-6 <= elapsed and elapsed_upper_ok,
              'main_elapsed_s does not satisfy the recorder duration contract')
        check(seconds-1-1e-6 <= end-main and summary_upper_ok,
              'summary monotonic time does not satisfy the recorder duration contract')
        capture_window = end-ready if end >= ready else None
    monotonic = []
    for n, (record, event) in enumerate(zip(records, packet_events), 1):
        check(type(event.get('packet')) is int and event['packet'] == n,
              'sidecar packet sequence mismatch at packet %d' % n)
        for key in ('pcap_sec', 'pcap_usec', 'captured', 'original'):
            check(type(event.get(key)) is int and event[key] == record[key],
                  'sidecar '+key+' mismatch at packet %d' % n)
        stamp = event.get('monotonic_s')
        if check(_number(stamp), 'invalid monotonic timestamp at packet %d' % n):
            if times_ok:
                check(ready-1e-6 <= stamp <= end+1e-6, 'packet monotonic time outside capture window at %d' % n)
            if monotonic:
                check(stamp >= monotonic[-1], 'packet monotonic timestamps reversed at %d' % n)
            monotonic.append(stamp)

    directions = {name: {'packets': 0, 'payload_bytes': 0} for name in ('to_peer', 'from_peer')}
    fragmented, nonmatching = 0, 0
    for n, record in enumerate(records, 1):
        try:
            packet = _tcp(record['data'])
            if packet is None:
                nonmatching += 1
            elif packet.get('fragmented'):
                fragmented += 1
            else:
                bucket = directions[packet['direction']]
                bucket['packets'] += 1
                bucket['payload_bytes'] += packet['payload_bytes']
        except (ValueError, struct.error) as exc:
            errors.append('packet %d: %s' % (n, exc))
    check(nonmatching == 0, 'saved packets fall outside the required peer/TCP-port filter')
    check(fragmented == 0, 'fragmented IPv4 records cannot qualify the exact TCP-port filter without reassembly')
    if fragmented:
        warnings.append('%d fragmented IPv4 records were not reassembled or counted as TCP payload/port evidence' % fragmented)
    count = sum(v['packets'] for v in directions.values())
    payload = sum(v['payload_bytes'] for v in directions.values())
    observed_window = monotonic[-1]-monotonic[0] if len(monotonic) >= 2 else None
    stamps_us = [r['pcap_sec']*1000000+r['pcap_usec'] for r in records]
    regressions = sum(b < a for a, b in zip(stamps_us, stamps_us[1:]))
    if regressions:
        warnings.append('PCAP wall-clock timestamps regress; rates use sidecar monotonic time')
    complete = not errors
    if complete and not count:
        warnings.append('Recording is complete but contains no classified peer TCP5555 traffic; the path is unproved')
    return {
        'recording_complete': complete,
        'target_traffic_observed': pcap_valid and count > 0,
        'both_directions_observed': pcap_valid and all(v['packets'] > 0 for v in directions.values()),
        'errors': errors, 'warnings': warnings, 'limits': limits,
        'hashes': {'pcap_sha256': hashlib.sha256(pcap_bytes).hexdigest(),
                   'events_sha256': hashlib.sha256(events_bytes).hexdigest()},
        'metrics': {'pcap_header': header, 'pcap_structurally_valid': pcap_valid,
                    'pcap_bytes': len(pcap_bytes), 'events_bytes': len(events_bytes),
                    'combined_bytes': len(pcap_bytes)+len(events_bytes), 'packets': len(records),
                    'truncated_packets': truncations, 'fragmented_ip_records_unclassified': fragmented,
                    'nonmatching_records': nonmatching, 'directions': directions,
                    'target_packets': count, 'tcp_payload_bytes_including_retransmissions': payload,
                    'main_elapsed_s': elapsed, 'ready_to_summary_s': capture_window,
                    'deadline_policy_applied': applied_policy,
                    'recorder_source_policy_pair_verified': provenance_matches,
                    'recorder_source_sha256': source_hash,
                    'observed_packet_window_monotonic_s': observed_window,
                    'pcap_timestamp_window_s': (max(stamps_us)-min(stamps_us))/1e6 if stamps_us else None,
                    'pcap_timestamp_regressions': regressions,
                    'target_packets_per_capture_second': count/capture_window if capture_window and capture_window > 0 else None,
                    'target_payload_bytes_per_capture_second': payload/capture_window if capture_window and capture_window > 0 else None,
                    'target_packets_per_observed_packet_second': count/observed_window if observed_window and observed_window > 0 else None,
                    'tcp_reassembly_performed': False, 'application_framing_assessed': False,
                    'handshake_completeness_assessed': False},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pcap', type=Path)
    parser.add_argument('events', type=Path)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args(argv)
    try:
        result = inspect_capture(args.pcap.read_bytes(), args.events.read_bytes(),
                                 json.loads(args.receipt.read_text()))
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, 'Input error: '+str(exc)+'\n')
    rendered = json.dumps(result, indent=2, allow_nan=False)+'\n'
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end='')
    return 0 if result['recording_complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
