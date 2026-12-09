#!/usr/bin/env python3
"""Actual local socket error paths; inert sender, no receiver or vehicle access."""
import argparse
import json
import os
from pathlib import Path
import select
import socket
import subprocess
import tempfile
import time

from broker_backlog_recovery import read_exact


def run(build, case, role):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        trace = tmp / 'trace'
        broker = socket.socket(socket.AF_UNIX)
        broker.bind(str(tmp / 'broker'))
        broker.listen(4)
        broker.settimeout(1)
        fallback = socket.socket(socket.AF_UNIX)
        fallback.bind(str(tmp / 'worker'))
        fallback.listen(4)
        fallback.settimeout(.1)
        if case == 'missing-broker':
            broker.close()
            (tmp / 'broker').unlink()
        env = os.environ.copy()
        env.update(LD_PRELOAD=str(build / 'libhandoff.so'), LD_LIBRARY_PATH=str(build),
                   SUPRA_HUD_HANDOFF=str(tmp / 'worker'),
                   SUPRA_HUD_BROKER_SOCKET=str(tmp / 'broker'),
                   SUPRA_HUD_FACTORY_ROLE=role,
                   SUPRA_HUD_TRACE_FILE=str(trace))
        start = time.monotonic()
        process = subprocess.Popen([str(build / 'hook-driver'), 'clean'], env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if case == 'missing-broker':
            peer, _ = fallback.accept()
            peer.settimeout(1)
            assert read_exact(peer, 7) == b'YIELD1\n'
            peer.sendall(b'CLEAN\n')
            peer.close()
        else:
            peer, _ = broker.accept()
            peer.settimeout(1)
            header = read_exact(peer, 12)
            assert header == b'PRE1' + bytes([role == 'hmi', 0, 0, 0]) + (32).to_bytes(4, 'big')
            packet = read_exact(peer, 32)
            expected = bytearray(32)
            expected[:2] = b'\xb0\x0e' if role == 'hmi' else b'\xb0\x06'
            expected[19] = 100 if role == 'hmi' else 200
            assert packet == expected
            assert not select.select([process.stdout], [], [], .02)[0]
            if case == 'split-clean':
                peer.sendall(b'CL')
                assert not select.select([process.stdout], [], [], .02)[0]
                peer.sendall(b'EAN\n')
            elif case == 'uncertain':
                peer.sendall(b'UNCERTAIN\n')
            elif case == 'lost-reply':
                peer.close()
            elif case == 'truncated-reply':
                peer.sendall(b'CLE')
                peer.close()
            elif case != 'silent-broker':
                raise AssertionError(case)
        stdout, stderr = process.communicate(timeout=4)
        elapsed = time.monotonic() - start
        assert process.returncode == 0 and stdout == b'FACTORY_SEND\n'
        assert stderr == b''
        peer.close()
        events = trace.read_text()
        if case == 'missing-broker':
            assert 'stage=connect errno=2' in events
            assert 'BROKER_CONNECT_FAILED' in events
            assert ' CLEAN\n' in events
        else:
            assert ('BROKER_CLEAN' in events) == (case == 'split-clean')
            assert ('BROKER_UNCERTAIN' in events) == (case != 'split-clean')
            # Once any PRE1 bytes have been sent, neither retry the request nor
            # call legacy YIELD: the supervisor may already own that request.
            assert not select.select([broker, fallback], [], [], .03)[0]
        if case == 'silent-broker':
            assert 2.8 <= elapsed < 3.7, elapsed
        else:
            assert elapsed < 1, elapsed
        broker.close()
        fallback.close()
        return dict(case=case, role=role, passed=True,
                    elapsed_seconds=round(elapsed, 4), trace=events)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('--role', choices=('nav', 'hmi'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    rows = [run(args.build.resolve(), case, args.role) for case in
            ('split-clean', 'missing-broker', 'uncertain', 'lost-reply',
             'truncated-reply', 'silent-broker')]
    args.output.write_text(json.dumps(rows, indent=2) + '\n')
    print(json.dumps({'passed': len(rows), 'role': args.role}))
