#!/usr/bin/env python3
"""Audit closed emulator SPI records without inferring absent acknowledgments.

The retained peripheral contract is four 16-byte transfers per packet, then a
one-byte master acknowledgment (the slave trace pads that byte to four bytes).
CRC checks below classify those fixed transfer groups; a rejected group is not
proof of corrupt physical traffic. These are emulator logs, not vehicle captures.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import zlib


def transfers(path, timestamped):
    data = path.read_bytes()
    if data and not data.endswith(b'\n'):
        raise ValueError('Incomplete final record: ' + str(path))
    result = []
    for number, line in enumerate(data.decode('ascii').splitlines(), 1):
        fields = line.split()
        if timestamped:
            stamp, fields = int(fields[0]), fields[1:]
        else:
            stamp = None
        if not fields or fields[0] != 'x':
            continue
        payload = bytes.fromhex(''.join(fields[1:]))
        if len(payload) not in ((4, 16) if timestamped else (1, 16)):
            raise ValueError('Unexpected transfer length at line ' + str(number))
        result.append(dict(line=number, time_ms=stamp, data=payload))
    stamps = [r['time_ms'] for r in result if r['time_ms'] is not None]
    if stamps != sorted(stamps):
        raise ValueError('Graphics-processor timestamps regressed')
    return result


def audit(master, slave):
    mismatches = []
    for i, (a, b) in enumerate(zip(master, slave)):
        if len(b['data']) != (4 if len(a['data']) == 1 else 16):
            mismatches.append(i)
    aligned = len(master) == len(slave) and not mismatches
    result = dict(transfer_counts=[len(master), len(slave)],
                  transfer_lengths_match=aligned, mismatch_indices=mismatches[:32],
                  physical_capture=False)
    if not aligned:
        result['interpretation'] = 'No cross-direction correlation after unmatched records'
        return result
    acks = []
    groups = []
    current = []
    for i, (a, b) in enumerate(zip(master, slave)):
        if len(a['data']) == 1:
            acks.append(dict(index=i, time_ms=b['time_ms'],
                             master=a['data'].hex(), slave=b['data'][:1].hex(),
                             slave_padding_zero=b['data'][1:] == b'\0\0\0'))
            current = []
            continue
        current.append((a, b))
        if len(current) != 4:
            continue
        flags = []
        heads = []
        for side in (0, 1):
            raw = b''.join(pair[side]['data'] for pair in current)
            packet = b''.join(raw[j:j+4][::-1] for j in range(0, 64, 4))
            flags.append(zlib.crc32(packet[:60]) == int.from_bytes(packet[60:], 'big'))
            heads.append(packet[:3].hex())
        groups.append(dict(index=i, time_ms=b['time_ms'], crc_valid=flags, headers=heads))
        current = []
    last_ack = acks[-1] if acks else None
    result.update(
        acknowledgments=len(acks),
        acknowledgment_values=dict(collections.Counter(x['master']+'/'+x['slave'] for x in acks)),
        slave_padding_zero=all(x['slave_padding_zero'] for x in acks),
        last_ack=last_ack,
        last_transfer_ms=slave[-1]['time_ms'] if slave else None,
        tail_transfers_after_last_ack=len(master)-last_ack['index']-1 if last_ack else len(master),
        tail_ms_after_last_ack=slave[-1]['time_ms']-last_ack['time_ms'] if last_ack else None,
        fixed_four_transfer_groups=len(groups),
        crc_valid_groups=[sum(g['crc_valid'][s] for g in groups) for s in (0, 1)],
        final_groups=groups[-8:], incomplete_final_group_transfers=len(current),
        limitation='Fixed transfer grouping; CRC rejection is not a claim of physical corruption. No missing ACK is fabricated.')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--paired', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    assert (args.paired/'boot/exit.json').is_file(), 'Only closed emulator boots'
    paths = [args.paired/'boot/supra-mid/run'/name for name in ('link.in', 'link.out')]
    report = audit(transfers(paths[0], False), transfers(paths[1], True))
    report['inputs'] = {str(p): dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    report['scope'] = __doc__
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: report.get(k) for k in ('transfer_lengths_match', 'acknowledgments', 'tail_ms_after_last_ack')}))


if __name__ == '__main__':
    main()
