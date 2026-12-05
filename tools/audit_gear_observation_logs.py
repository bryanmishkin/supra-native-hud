#!/usr/bin/env python3
"""Audit existing held-gear probe stdout; never connects or sends requests.

Labels come from the operator, not inferred payload meanings. D09 replies must
follow a Get for their registered provider; no wire transaction ID is available.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


def audit(path):
    raw = path.read_bytes()
    providers, requests, counts = {}, {}, Counter()
    self_address = None
    times = []
    for line in raw.decode('utf-8').splitlines():
        fields = dict(re.findall(r'(\w+)=(\S+)', line))
        if line.startswith('REGISTER '):
            assert fields['accepted'] == '1'
            self_address = int(fields['self'], 16)
        elif line.startswith('REGISTRY '):
            assert fields['accepted'] == '1'
        elif line.startswith('PROVIDER '):
            key, address = int(fields['key'], 16), int(fields['address'], 16)
            assert key not in providers or providers[key] == address
            providers[key] = address
        elif line.startswith('GET '):
            assert fields['sent'] == '1'
            key, function = int(fields['key'], 16), int(fields['function'], 16)
            assert key in providers
            requests.setdefault((key, function), []).append(int(line.split()[1]))
        elif line.startswith('RAW '):
            timestamp = int(line.split()[1])
            key = (int(fields['block'], 16) << 8) | int(fields['instance'], 16)
            function = int(fields['function'], 16)
            assert key in providers and int(fields['src'], 16) == providers[key]
            assert int(fields['dst'], 16) == self_address
            assert fields['truncated'] == '0'
            payload = bytes.fromhex(fields['payload'])
            assert len(payload) == int(fields['bytes'])
            if function == 0xd09:
                assert (key, function) in requests
                assert requests[key, function][0] <= timestamp
            identity = (key, function, int(fields['op']), int(fields['tx']),
                        int(fields['varTag']), int(fields['varVal']), payload.hex())
            counts[identity] += 1
            times.append(timestamp)
    assert self_address is not None and times and requests
    assert times == sorted(times), 'monotonic RAW timestamps went backwards'
    return dict(file=path.name, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                self_address=f'{self_address:04x}', raw_first_ms=times[0],
                raw_last_ms=times[-1], raw_records=len(times),
                providers={f'{k:04x}': f'{v:04x}' for k, v in providers.items()},
                get_counts={f'{k:04x}/{f:04x}': len(t) for (k, f), t in requests.items()},
                groups=[dict(key=f'{k:04x}', function=f'{f:04x}', operation=op,
                             transmission=tx, variant_tag=tag, variant_value=value,
                             payload=data, count=count)
                        for (k, f, op, tx, tag, value, data), count in sorted(counts.items())])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists(), 'refusing to overwrite evidence'
    windows = {label: audit(a.directory / f'{label}.stdout')
               for label in ('neutral', 'reverse', 'first')}
    report = dict(windows=windows,
                  limits='Original captured client logs; held labels supplied by owner. Temporal Get/reply association, not a transaction-ID proof. No raw CAN or physical source/coding identity is present.')
    with a.output.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps({label: w['raw_records'] for label, w in windows.items()}))


if __name__ == '__main__':
    main()
