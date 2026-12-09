#!/usr/bin/env python3
"""Real AF_UNIX backlog pressure against the hook and an inert factory stand-in.

Linux-only local test. No car, packet injection, receiver or live service.
The legacy mode preserves the negative control before changing the hook.
"""
import argparse, errno, json, os, select, socket, subprocess, tempfile, time
from pathlib import Path

def read_exact(c, size):
    data = b''
    while len(data) < size:
        part = c.recv(size-len(data))
        assert part, 'Unexpected broker EOF'
        data += part
    return data

def exercise(build, mode, release=True, role='hmi'):
    with tempfile.TemporaryDirectory() as tmp:
        path = str(Path(tmp)/'broker')
        trace = Path(tmp)/'trace'
        server = socket.socket(socket.AF_UNIX)
        server.bind(path); server.listen(1); server.settimeout(4)
        fillers = []
        for _ in range(16):
            c = socket.socket(socket.AF_UNIX); c.setblocking(False)
            try: c.connect(path); fillers.append(c)
            except BlockingIOError as e:
                assert e.errno in (errno.EAGAIN, errno.EWOULDBLOCK)
                c.close(); break
        else: raise AssertionError('Could not establish actual queue pressure')
        assert fillers
        env = os.environ.copy()
        env.update(LD_PRELOAD=str(build/'libhandoff.so'), LD_LIBRARY_PATH=str(build), SUPRA_HUD_HANDOFF=str(Path(tmp)/'absent-worker'),
            SUPRA_HUD_BROKER_SOCKET=path, SUPRA_HUD_FACTORY_ROLE=role, SUPRA_HUD_TRACE_FILE=str(trace))
        start = time.monotonic()
        p = subprocess.Popen([str(build/'hook-driver'), 'clean'], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        premature = bool(select.select([p.stdout], [], [], .15)[0])
        if mode == 'legacy':
            assert premature, 'Negative control no longer reproduces'
            stdout, stderr = p.communicate(timeout=1)
            assert p.returncode == 0 and stdout == b'FACTORY_SEND\n' and not stderr
            assert 'BROKER_CLEAN' not in trace.read_text()
        else:
            assert not premature, 'Factory send escaped before pre-send registration'
            if release:
                for _ in fillers:
                    c, _ = server.accept(); c.close()
                c, _ = server.accept(); c.settimeout(2)
                h = read_exact(c, 12)
                assert h[:8] == b'PRE1' + bytes([role == 'hmi', 0, 0, 0])
                n = int.from_bytes(h[8:], 'big'); packet = read_exact(c,n)
                expected = bytearray(32)
                expected[:2] = b'\xb0\x0e' if role == 'hmi' else b'\xb0\x06'
                expected[19] = 100 if role == 'hmi' else 200
                assert n == 32 and packet == expected
                assert not select.select([p.stdout], [], [], .03)[0]
                c.sendall(b'CLEAN\n'); c.close()
            stdout, stderr = p.communicate(timeout=4)
            assert p.returncode == 0 and stdout == b'FACTORY_SEND\n' and not stderr
            events = trace.read_text()
            assert 'BROKER_CONNECT_RETRY' in events
            assert ('BROKER_CLEAN' in events) == release
            if not release: assert 'BROKER_CONNECT_FAILED' in events and 2.8 <= time.monotonic()-start < 3.7
        elapsed = time.monotonic()-start
        for c in fillers: c.close()
        server.close()
        return dict(mode=mode, role=role, queue_connections=len(fillers), queue_released=release,
            premature_factory_send=premature, elapsed_seconds=round(elapsed,4),
            trace=trace.read_text(), passed=True,
            scope='Real local Linux socket backlog and original hook ABI; not a QNX/vehicle errno measurement')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('build',type=Path)
    p.add_argument('--legacy',action='store_true');p.add_argument('--output',type=Path,required=True)
    p.add_argument('--role',choices=('nav','hmi'),default='hmi');a=p.parse_args()
    rows=[exercise(a.build.resolve(),'legacy' if a.legacy else 'candidate',role=a.role)]
    if not a.legacy: rows.append(exercise(a.build.resolve(),'candidate',False,role=a.role))
    a.output.write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
