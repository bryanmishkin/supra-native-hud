#!/usr/bin/env python3
"""Actual supervisor persistence paths with disclosed local-only test ingress.

Both factory lanes remain unknown. No worker, capture interface or receiver is
started. This checks the evidence/stop policy, not an actual vehicle packet.
"""
import json
from pathlib import Path
import socket
import struct
import subprocess
import sys
import tempfile
import time

resident, output = map(Path, sys.argv[1:])
results = []
for case in ('missing_registration', 'packet_mismatch'):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / 'release'
        state = Path(tmp) / 'state'
        root.mkdir(mode=0o700)
        (root / 'enabled').write_bytes(b'SUPRA-PERSISTENT-1\n')
        process = subprocess.Popen([str(resident.resolve()), str(root), str(state), 'test-only'],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 2
            while not (state / 'ready').exists():
                assert time.monotonic() < deadline and process.poll() is None
                time.sleep(.01)
            def command(header, packet):
                with socket.socket(socket.AF_UNIX) as sock:
                    sock.settimeout(2)
                    sock.connect(str(state / 'factory.sock'))
                    sock.sendall(header + struct.pack('>I', len(packet)) + packet)
                    return sock.recv(64)
            packet = struct.pack('>HHIHHBBBBII', 0xb006, 8, 16, 1, 10, 1, 1, 0, 0, 200, 0)
            if case == 'packet_mismatch':
                assert command(b'PRE1\0\0\0\0', packet) == b'CLEAN\n'
            observed = packet[:-1] + b'\1'
            assert command(b'TESTREQ1', observed) == b'ERROR\n'
            stdout, stderr = process.communicate(timeout=3)
            assert process.returncode == 2 and not stdout and not stderr
            assert (root / 'disabled').read_bytes() == b'factory send without pre-send coverage\n'
            assert (root / 'enabled').read_bytes() == b'SUPRA-PERSISTENT-1\n'
            assert not (state / 'factory.sock').exists()
            assert not (state / 'worker.starts').exists()
            assert (state / 'failed-factory-observed.bin').read_bytes() == observed
            if case == 'packet_mismatch':
                assert (state / 'failed-factory-presend.bin').read_bytes() == packet
            else:
                assert not (state / 'failed-factory-presend.bin').exists()
            assert json.loads((state / 'coverage-failure.json').read_text())['kind'] == case
            fault = json.loads((root / 'fault-recent-0.json').read_text())
            assert fault['coverage_failure'] == case and fault['cleanup_proven']
            assert fault['uncovered_observed_bytes'] == len(observed)
            assert fault['uncovered_presend_bytes'] == (len(packet) if case == 'packet_mismatch' else 0)
            critical=[json.loads(line) for path in (root/'trips-v22').glob('*.critical.jsonl') for line in path.read_text().splitlines()]
            assert any(r.get('resident_terminal') and r.get('cleanup_proven') for r in critical),critical
            if case=='packet_mismatch':
                assert any(r.get('factory_withdrawal') and r['service']==0xb006 and r['method']==8 and r['cleanup'] for r in critical),critical
            results.append(dict(case=case, retained_critical_evidence=True, passed=True, exact_original_bytes=True,
                                persistent_inhibition=True, enable_unchanged=True,
                                no_worker_started=True))
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=4)
output.write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({'supervisor_evidence_cases_passed': len(results)}))
