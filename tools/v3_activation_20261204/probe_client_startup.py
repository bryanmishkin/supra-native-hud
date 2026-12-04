#!/usr/bin/env python3
"""Observe an unchanged supplied client in a disposable, network-none Linux container.

The UDP endpoint is an inert loopback recorder: it never sends a reply and is not
an emulator or protocol implementation. This test cannot establish compatibility.
No installation linkage, entitlement or target checks are overridden.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import socket
import subprocess
import time


EXPECTED = '73212b7f4311d632b0c0062a23f2caf838017a14e42170db3aa04452df1d0255'
MAX_LOG = 1024 * 1024
MAX_RECORDS = 256


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tools', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--mode', choices=('help', 'connect'), required=True)
    ap.add_argument('--seconds', type=float, default=15)
    args = ap.parse_args()
    if not 1 <= args.seconds <= 30:
        ap.error('duration must be 1..30 seconds')
    if not os.environ.get('DISPLAY'):
        ap.error('Run the whole probe inside xvfb-run so child dialogs keep their display')
    # Require the caller to establish and separately record Docker network=none.
    interfaces = {p.name: int((p / 'flags').read_text(), 16)
                  for p in Path('/sys/class/net').iterdir() if p.is_dir()}
    # Docker's kernel may expose unconfigured, DOWN tunnel devices even with
    # network=none. They must not be confused with an active network interface.
    if sorted(n for n, flags in interfaces.items() if flags & 1) != ['lo']:
        raise RuntimeError('This probe requires loopback as the only UP interface')
    routes = Path('/proc/net/route').read_text()
    if any(line.split()[0] != 'lo' for line in routes.splitlines()[1:] if line.strip()):
        raise RuntimeError('This probe refuses non-loopback IPv4 routes')
    exe = args.tools.resolve() / 'rtserv2.exe'
    if sha(exe.read_bytes()) != EXPECTED:
        raise RuntimeError('Unexpected supplied client identity')
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'probe-source.py').write_bytes(Path(__file__).read_bytes())
    report = {'scope': __doc__, 'mode': args.mode, 'interfaces': interfaces,
              'routes': routes, 'client_sha256': EXPECTED, 'source_sha256': sha(Path(__file__).read_bytes()),
              'records': [], 'log_bytes': 0, 'limit_reached': False,
              'target_replies_sent': 0, 'error': None}
    start = time.monotonic()
    child = None
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock, selectors.DefaultSelector() as sel:
        sock.bind(('127.0.0.1', 0))
        sock.setblocking(False)
        report['inert_endpoint'] = list(sock.getsockname())
        command = ['/usr/lib/wine/wine', str(exe)]
        command += ['-help'] if args.mode == 'help' else ['-udp', '127.0.0.1:%d' % sock.getsockname()[1]]
        report['argv'] = command
        sel.register(sock, selectors.EVENT_READ, 'udp')
        try:
            with (out / 'console.log').open('xb') as log:
                child = subprocess.Popen(command, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         start_new_session=True, close_fds=True)
                os.set_blocking(child.stdout.fileno(), False)
                sel.register(child.stdout, selectors.EVENT_READ, 'console')
                while time.monotonic() - start < args.seconds:
                    for key, _ in sel.select(min(.1, args.seconds - (time.monotonic() - start))):
                        if key.data == 'udp':
                            raw, peer = sock.recvfrom(65535)
                            if len(report['records']) >= MAX_RECORDS:
                                report['limit_reached'] = True
                                break
                            name = 'datagram-%03d.bin' % len(report['records'])
                            with (out / name).open('xb') as f:
                                f.write(raw)
                            report['records'].append({'file': name, 'bytes': len(raw),
                                'sha256': sha(raw), 'peer': list(peer), 'elapsed': time.monotonic() - start})
                        else:
                            raw = os.read(key.fileobj.fileno(), 8192)
                            if not raw:
                                sel.unregister(key.fileobj)
                                continue
                            if report['log_bytes'] + len(raw) > MAX_LOG:
                                report['limit_reached'] = True
                                break
                            log.write(raw)
                            report['log_bytes'] += len(raw)
                    if report['limit_reached']:
                        break
        except BaseException as e:
            report['error'] = repr(e)
            raise
        finally:
            if child:
                report['returncode_before_cleanup'] = child.poll()
                # The process group belongs to this invocation; no global Wine kill.
                try:
                    os.killpg(child.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait(timeout=2)
                child.stdout.close()
                report['returncode_after_cleanup'] = child.returncode
            report['elapsed'] = time.monotonic() - start
            report['client_unchanged'] = sha(exe.read_bytes()) == EXPECTED
            report['datagram_count'] = len(report['records'])
            report['remaining_wine_helpers'] = 'Dispose only the owning container after evidence export'
            (out / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
