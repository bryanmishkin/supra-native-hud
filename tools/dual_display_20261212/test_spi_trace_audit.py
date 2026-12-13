#!/usr/bin/env python3
"""Synthetic controls for the offline SPI provenance audit; no emulator I/O."""
import tempfile
import unittest
from pathlib import Path
import zlib
from audit_spi_trace import audit, transfers


def packet_records():
    packet = bytes([0, 0, 7])+b'\xff'*57
    packet += zlib.crc32(packet).to_bytes(4, 'big')
    wire = b''.join(packet[i:i+4][::-1] for i in range(0, 64, 4))
    return [dict(line=i+1, time_ms=i, data=wire[i*16:(i+1)*16]) for i in range(4)]


class AuditTests(unittest.TestCase):
    def test_valid_group_and_explicit_ack(self):
        rows = packet_records()
        a = rows+[dict(line=5, time_ms=None, data=b'\xd0')]
        b = rows+[dict(line=5, time_ms=4, data=b'\xd0\0\0\0')]
        r = audit(a, b)
        self.assertEqual(r['crc_valid_groups'], [1, 1])
        self.assertEqual(r['acknowledgments'], 1)
        self.assertEqual(r['tail_ms_after_last_ack'], 0)

    def test_missing_ack_not_invented(self):
        r = audit(packet_records(), packet_records())
        self.assertEqual(r['acknowledgments'], 0)
        self.assertIsNone(r['last_ack'])
        self.assertIsNone(r['tail_ms_after_last_ack'])

    def test_corrupt_group_not_accepted(self):
        rows = packet_records()
        rows[0]['data'] = bytes([rows[0]['data'][0]^1])+rows[0]['data'][1:]
        self.assertEqual(audit(rows, packet_records())['crc_valid_groups'], [0, 1])

    def test_missing_transfer_refuses_correlation(self):
        r = audit(packet_records(), packet_records()[:-1])
        self.assertFalse(r['transfer_lengths_match'])
        self.assertNotIn('acknowledgments', r)

    def test_wrong_length_refuses_correlation(self):
        rows = packet_records()
        rows[0]['data'] = b'\0'*4
        r = audit(packet_records(), rows)
        self.assertEqual(r['mismatch_indices'], [0])
        self.assertNotIn('acknowledgments', r)

    def test_nonzero_padding_retained(self):
        a = [dict(line=1, time_ms=None, data=b'\xd0')]
        b = [dict(line=1, time_ms=3, data=b'\xd0\0\1\0')]
        self.assertFalse(audit(a, b)['slave_padding_zero'])

    def test_partial_line_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'input'; p.write_bytes(b'x d0')
            with self.assertRaisesRegex(ValueError, 'Incomplete'):
                transfers(p, False)

    def test_timestamp_regression_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'input'; p.write_text('10 x d0 00 00 00\n9 x d0 00 00 00\n')
            with self.assertRaisesRegex(ValueError, 'regressed'):
                transfers(p, True)


if __name__ == '__main__':
    unittest.main()
