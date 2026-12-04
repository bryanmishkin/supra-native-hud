#!/usr/bin/env python3
"""Read exact bootloader download-region metadata; never claim load admission."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from verify_boot_agent import KERNEL_SHA
from verify_services import loader_sections


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--decoded', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    with args.out.open('x') as output:
        report = {'scope': __doc__, 'passed': False,
                  'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        try:
            package = next(p for p in json.loads((args.decoded/'report.json').read_text())['packages']
                           if p['name'] == 'flsl_00005ffa.bin.007_001_001')
            sections = package['boot_sections']
            assert len(sections) == 8 and sections[0]['sha256'] == KERNEL_SHA
            selected = next(s for s in sections if s['address'] == 0x40943e80)
            data = Path(selected['file']).read_bytes()
            assert hashlib.sha256(data).hexdigest() == selected['sha256']
            rows = loader_sections(data, selected['address'])
            # Validate the complete linked metadata chain, not just matching text.
            by_address, pointed = {}, set()
            for offset in range(0, len(data)-24, 4):
                nxt, name, address, size, flags, reserved = struct.unpack_from('<6I', data, offset)
                if name != selected['address']+offset+24:
                    continue
                end = data.find(b'\0', offset+24)
                if end < 0 or data[offset+24:offset+25] != b'.':
                    continue
                label = data[offset+24:end].decode('ascii')
                by_address[selected['address']+offset] = (nxt, label)
                if nxt:
                    pointed.add(nxt)
            roots = set(by_address)-pointed
            assert len(roots) == 1
            cursor, seen = roots.pop(), set()
            while cursor:
                assert cursor in by_address and cursor not in seen
                seen.add(cursor); cursor = by_address[cursor][0]
            assert seen == set(by_address)
            for row in rows.values():
                assert int(row['record'], 16) in seen
            assert rows['.download']['size'] == 0
            assert (rows['.mr_rwe__download']['start'], rows['.mr_rwe__download']['size']) == ('0x453f9000', 0x200000)
            assert (rows['.mr__core']['start'], rows['.mr__core']['size']) == ('0x455f9000', 0x200000)
            report.update(passed=True, input=selected, sections=rows,
                          linked_records=len(seen), external_admission_demonstrated=False,
                          limit='Linked metadata reservation only; no allocation, executable load, start or graphics integration.')
        finally:
            json.dump(report, output, indent=2); output.write('\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
