#!/usr/bin/env python3
"""Small offline false-success controls; all network frames are synthetic."""
import copy
import json
import struct
import unittest

from inspect_most_capture import CORRECTED_SOURCE_SHA256, DEFAULTS, FINAL_LINE, FILTER, inspect_capture


def tcp_frame(reverse=False, payload=b'pilot'):
    source = bytes((160, 48, 199, 119))
    destination = bytes((160, 48, 199, 253))
    sport, dport = 40123, 5555
    if reverse:
        source, destination, sport, dport = destination, source, dport, sport
    ip = struct.pack('!BBHHHBBH4s4s', 0x45, 0, 40+len(payload), 1, 0, 64, 6, 0, source, destination)
    # PSH/ACK only: the positive pilot fixture intentionally lacks a SYN.
    tcp = struct.pack('!HHIIBBHHH', sport, dport, 100, 200, 0x50, 0x18, 4096, 0, 0)
    return bytes(12)+b'\x08\x00'+ip+tcp+payload


def encoded(rows):
    return b''.join((json.dumps(row, separators=(',', ':'))+'\n').encode() for row in rows)


def fixture(packets=(), endian='<'):
    pcap = struct.pack(endian+'IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)
    rows = [{'kind': 'capture_start', 'offline': False, 'interface': 'veom0',
             'filter': FILTER, 'monotonic_s': 100.1, 'main_entry_s': 100.0,
             'seconds_limit': 15, 'combined_byte_limit': 524288, 'free_space_reserve': 8388608,
             'packet_limit': 2048, 'promiscuous': False, 'transmitted': 0}]
    for n, packet in enumerate(packets, 1):
        sec, usec = 1796415334+n, 123456
        pcap += struct.pack(endian+'IIII', sec, usec, len(packet), len(packet))+packet
        rows.append({'kind': 'packet', 'packet': n, 'monotonic_s': 101.0+n,
                     'pcap_sec': sec, 'pcap_usec': usec, 'captured': len(packet), 'original': len(packet)})
    rows.append({'kind': 'capture_summary', 'packets': len(packets), 'pcap_bytes': len(pcap),
                 'truncated_packets': 0, 'budget_dropped_packets': 0, 'kernel_stats_valid': True,
                 'kernel_drops': 0, 'interface_drops': 0, 'monotonic_s': 114.01,
                 'reason': 'duration', 'capture_ready': True, 'main_elapsed_s': 14.010001,
                 'combined_byte_limit': 524288, 'actual_bytes_before_summary': len(pcap)+len(encoded(rows)),
                 'transmitted': 0})
    receipt = dict(DEFAULTS, observed_returncode=0, timed_out=False, run_marker_verified=True,
                   final_stderr=FINAL_LINE+'\n', files_stable=True)
    return pcap, rows, receipt


class CaptureControls(unittest.TestCase):
    def test_quiet_capture_can_complete_without_path_evidence(self):
        pcap, rows, receipt = fixture()
        result = inspect_capture(pcap, encoded(rows), receipt)
        self.assertTrue(result['recording_complete'], result['errors'])
        self.assertFalse(result['target_traffic_observed'])
        self.assertFalse(result['both_directions_observed'])

    def test_midstream_both_directions_and_exact_payload_counts(self):
        for endian in ('<', '>'):
            with self.subTest(endian=endian):
                pcap, rows, receipt = fixture((tcp_frame(payload=b'abc'), tcp_frame(True, b'12345')), endian)
                result = inspect_capture(pcap, encoded(rows), receipt)
                self.assertTrue(result['recording_complete'], result['errors'])
                self.assertTrue(result['target_traffic_observed'])
                self.assertTrue(result['both_directions_observed'])
                self.assertEqual(result['metrics']['tcp_payload_bytes_including_retransmissions'], 8)
                self.assertFalse(result['metrics']['handshake_completeness_assessed'])

    def test_single_direction_is_complete_but_not_bidirectional(self):
        pcap, rows, receipt = fixture((tcp_frame(),))
        result = inspect_capture(pcap, encoded(rows), receipt)
        self.assertTrue(result['recording_complete'], result['errors'])
        self.assertTrue(result['target_traffic_observed'])
        self.assertFalse(result['both_directions_observed'])

    def test_good_summary_cannot_override_failed_outcome_or_unstable_files(self):
        pcap, rows, receipt = fixture()
        for patch in ({'observed_returncode': 2}, {'observed_returncode': None},
                      {'observed_returncode': False}, {'timed_out': True},
                      {'run_marker_verified': False}, {'files_stable': False},
                      {'final_stderr': FINAL_LINE.replace('exit=0', 'exit=2')+'\n'}):
            with self.subTest(patch=patch):
                self.assertFalse(inspect_capture(pcap, encoded(rows), dict(receipt, **patch))['recording_complete'])

    def test_partial_pcap_and_partial_sidecar_are_rejected(self):
        pcap, rows, receipt = fixture((tcp_frame(),))
        self.assertFalse(inspect_capture(pcap[:-1], encoded(rows), receipt)['recording_complete'])
        self.assertFalse(inspect_capture(pcap, encoded(rows)[:-1], receipt)['recording_complete'])

    def test_packet_timestamp_mismatch_is_rejected(self):
        pcap, rows, receipt = fixture((tcp_frame(),))
        rows[1]['pcap_usec'] += 1
        self.assertFalse(inspect_capture(pcap, encoded(rows), receipt)['recording_complete'])

    def test_fragments_cannot_bypass_tcp_port_qualification(self):
        for fragment_field, ports in [(0x2000, (111, 222)), (1, (40123, 5555))]:
            with self.subTest(fragment_field=fragment_field):
                packet = bytearray(tcp_frame())
                struct.pack_into('!H', packet, 20, fragment_field)
                struct.pack_into('!HH', packet, 34, *ports)
                pcap, rows, receipt = fixture((bytes(packet),))
                result = inspect_capture(pcap, encoded(rows), receipt)
                self.assertFalse(result['recording_complete'])
                self.assertEqual(result['metrics']['fragmented_ip_records_unclassified'], 1)
                self.assertFalse(result['target_traffic_observed'])

    def test_corrected_deadline_requires_source_pin_and_strict_upper_bound(self):
        pcap, rows, legacy = fixture()
        rows[0]['monotonic_s'] = 100.75
        rows[-1]['actual_bytes_before_summary'] = len(pcap)+len(encoded(rows[:-1]))
        rows[-1].update(monotonic_s=115.5, main_elapsed_s=15.5)
        corrected = dict(legacy, deadline_policy='ceil_before_claim',
                         recorder_source_sha256=CORRECTED_SOURCE_SHA256)
        result = inspect_capture(pcap, encoded(rows), corrected)
        self.assertTrue(result['recording_complete'], result['errors'])
        self.assertEqual(result['metrics']['deadline_policy_applied'], 'ceil_before_claim')
        self.assertFalse(inspect_capture(pcap, encoded(rows), legacy)['recording_complete'])
        self.assertFalse(inspect_capture(pcap, encoded(rows), dict(corrected, recorder_source_sha256='0'*64))['recording_complete'])
        self.assertFalse(inspect_capture(pcap, encoded(rows), dict(legacy, recorder_source_sha256=CORRECTED_SOURCE_SHA256))['recording_complete'])
        rows[-1].update(monotonic_s=116.0, main_elapsed_s=16.0)
        self.assertFalse(inspect_capture(pcap, encoded(rows), corrected)['recording_complete'])

    def test_wrong_filter_limits_drops_and_short_duration_are_rejected(self):
        pcap, original, receipt = fixture()
        controls = [(0, 'filter', 'tcp'), (0, 'offline', True), (0, 'packet_limit', 2049),
                    (-1, 'kernel_drops', 1), (-1, 'truncated_packets', 1),
                    (-1, 'packets', 1), (-1, 'main_elapsed_s', 2.0)]
        for index, key, value in controls:
            with self.subTest(key=key):
                rows = copy.deepcopy(original)
                rows[index][key] = value
                self.assertFalse(inspect_capture(pcap, encoded(rows), receipt)['recording_complete'])


if __name__ == '__main__':
    unittest.main()
