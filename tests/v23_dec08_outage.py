"""Actual V2.3 worker against the Dec8 *modeled* diagnostic failure sequence.

The original log records ACK-only -> three pressure deadlines -> recovery,
and a concurrent gear deadline. It is not an original TCP capture. Request
timing, gear failure duration and changing RPM/gear below are explicit host
controls, not reconstructed vehicle packets. Only loopback ports are opened.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time

from v22_integration import V22Server
from standalone_integration import exact
from v221_diagnostic_stability import packet, unique_keys


def stamp(): return time.clock_gettime_ns(time.CLOCK_MONOTONIC) / 1e6
def sha(b): return hashlib.sha256(b).hexdigest()


class Selections(list):
    def __init__(self, peer): super().__init__(); self.peer = peer
    def append(self, item):
        super().append(item)
        method, body = item
        if method == 14:
            rid = int.from_bytes(body[32:36], 'big')
            if rid == 0:  # Native cleanup explicitly withdraws its selection.
                self.peer.withdrawals.append(dict(at=stamp(), rid=rid))
                return
            pixels = self.peer.resources.get(rid)
            assert pixels and len(pixels) == 230*36*4, 'selection without complete pixels'
            self.peer.selections.append(dict(at=stamp(), rid=rid, sha256=sha(pixels),
                                             nonzero=any(pixels)))


class Peer(V22Server):
    def __init__(self, root):
        super().__init__('gears', root)
        self.sent = []; self.selections = []; self.withdrawals = []; self.requests = Selections(self)
    def diagnostic(self, c):
        n, kind = struct.unpack('>IH', exact(c, 6)); q = exact(c, n)
        assert kind == 1 and len(q) == 5 and q[:3] == b'\xf4\x12\x22'
        did = int.from_bytes(q[3:], 'big'); assert did in (0x4205, 0x4201, 0x5940)
        self.order.append(did)
        if did == 0x4205: self.cycle += 1
        event = dict(at=stamp(), did=did, cycle=self.cycle, connection=self.connections,
                     request_hex=q.hex(), action='reply')
        self.sent.append(event)
        if 9 <= self.cycle <= 11:
            # Measured first pressure failure had only an ACK. Later failures
            # had no header. Identical repeated gear failures are log-suppressed;
            # keeping gear unavailable throughout is a disclosed extra control.
            if self.cycle == 9 and did == 0x4205:
                c.sendall(packet(2, q)); event['action'] = 'ack_only'
            else: event['action'] = 'no_reply'
            time.sleep(.108)
            return
        value = (bytes([0x0c if self.cycle < 12 else 0x81]) if did == 0x5940 else
                 ((0x31ae if self.cycle < 12 else 0x31b3) if did == 0x4205 else
                  (0x6348 if self.cycle < 12 else 0x634a)).to_bytes(2, 'big'))
        body = b'\x12\xf4\x62' + did.to_bytes(2, 'big') + value
        event['reply_hex'] = body.hex()
        time.sleep(.018)
        c.sendall(packet(2, q) + packet(1, body))


def run(executable, profile, out):
    out.mkdir(parents=True, exist_ok=False)
    results = []
    for style, name in ((1, 'wave'), (2, 'converge'), (3, 'orbit')):
        root = Path(tempfile.mkdtemp(prefix='v23outage-'))
        destination = out/name; peer = Peer(root)
        done = threading.Event(); source_events = []
        def source():
            i = 0
            while not done.is_set():
                at = stamp(); rpm = 3800 + (i % 5)*150
                tmp = root/'rpm-new'; tmp.write_text(f'{rpm} {int(at)}\n')
                tmp.replace(root/'rpm'); source_events.append(dict(at=at, rpm=rpm))
                i += 1; done.wait(.05)
        feeder = threading.Thread(target=source)
        try:
            peer.start(); feeder.start()
            (root/'style').write_text(str(style)+'\n'); (root/'color').write_text('5\n')
            for suffix in ('.lock', '.jsonl', '.previous.jsonl'):
                p = root/('trip'+suffix); p.touch(); p.chmod(0o600)
            env = {k: v for k, v in os.environ.items() if not k.startswith('SUPRA_')}
            env.update(SUPRA_TEST_RPM_FILE=str(root/'rpm'), SUPRA_V23_STYLE_FILE=str(root/'style'),
                       SUPRA_V23_COLOR_FILE=str(root/'color'), SUPRA_V22_TRIP_BASE=str(root/'trip'),
                       SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
            while not (root/'rpm').exists(): time.sleep(.001)
            p = subprocess.run([str(executable), '--parked-v2-wide-combined-candidate',
                str(profile), '127.0.0.1', '127.0.0.1', '127.0.0.1', 'test-only',
                '6', str(root/'journal')], capture_output=True, env=env, timeout=14)
            (root/'stdout').write_bytes(p.stdout); (root/'stderr').write_bytes(p.stderr)
            result = json.loads(p.stdout)
            assert p.returncode == 0 and result['cleanup_verified'], (name, result, p.stderr)
            assert not peer.resources and not peer.errors, (peer.resources.keys(), peer.errors)
            def rows(path):
                raw = path.read_bytes(); assert raw.endswith(b'\n')
                return [json.loads(x, object_pairs_hook=unique_keys) for x in raw.splitlines()]
            pressure = rows(root/'journal.pressure.jsonl'); display = rows(root/'journal')
            trips = rows(root/'trip.jsonl')
            failures = [r for r in pressure if r.get('boost_event') == 'failure']
            recovery = [r for r in pressure if r.get('boost_event') == 'recovered']
            assert len(failures) == 3 and len(recovery) == 1, (failures, recovery)
            assert all(r['stage'] == 'read_header' and r['reason'] == 'I/O deadline' for r in failures)
            assert failures[0]['enet_kind'] == 2 and failures[0]['header_hex'] == '000000050002'
            assert failures[1]['header_hex'] == failures[2]['header_hex'] == ''
            frames = [r for r in display if r.get('v2_frame')]
            gears = [r for r in display if r.get('manual_gear')]
            assert any(r['valid'] and r['gear'] == 0 for r in gears)
            assert any(not r['valid'] for r in gears[5:-5])
            assert gears[-1]['valid'] and gears[-1]['gear'] == 1
            assert frames[-1]['boost_visible']
            assert {r['dashboard_style'] for r in display if 'dashboard_style' in r} == {style}
            for frame in frames:
                if frame['boost_visible']:
                    assert 0 <= frame['monotonic_ms']-frame['absolute_ms'] <= 301
                    assert 0 <= frame['monotonic_ms']-frame['ambient_ms'] <= 301
            samples = [r['sample_ms'] for r in display if 'sample_ms' in r and 'rpm' in r]
            gap = max(b-a for a, b in zip(samples, samples[1:])); assert gap <= 200
            onset = next(r['at'] for r in peer.sent if r['action'] == 'ack_only')
            recovered_request = next(r['at'] for r in peer.sent if r['cycle'] == 12 and r['did'] == 0x4205)
            unavailable = [r for r in frames if onset < r['monotonic_ms'] < recovered_request and not r['boost_visible']]
            assert unavailable, 'expired data was not shown as unavailable'
            selected = [r for r in peer.selections if onset < r['at'] < recovered_request]
            assert len(selected) >= 5 and len({r['sha256'] for r in selected}) >= 5
            assert all(r['nonzero'] for r in selected)
            assert peer.withdrawals and all(r['at'] > recovered_request for r in peer.withdrawals)
            selection_gap = max(b['at']-a['at'] for a, b in zip(peer.selections, peer.selections[1:]))
            assert selection_gap <= 200, (name, selection_gap)
            first_return = next(r for r in frames if r['monotonic_ms'] >= recovered_request and r['boost_visible'])
            results.append(dict(layout=name, pressure_failures=3, recovered=1, cleanup=True,
                rpm_gap_ms=gap, max_selection_gap_ms=selection_gap,
                selections_during_outage=len(selected), frames=len(frames),
                recovered_selection_ms=first_return['monotonic_ms']-recovered_request,
                gear_recovered_as_simulated_first=True, valid_trip_events=len(trips)))
        finally:
            done.set()
            if feeder.is_alive(): feeder.join(2)
            peer.close()
            (root/'requests.json').write_text(json.dumps(peer.sent, indent=2)+'\n')
            (root/'selections.json').write_text(json.dumps(peer.selections, indent=2)+'\n')
            (root/'server-outcome.json').write_text(json.dumps(dict(errors=peer.errors,
                resources=list(peer.resources), withdrawals=peer.withdrawals), indent=2)+'\n')
            (root/'rpm-source.json').write_text(json.dumps(source_events, indent=2)+'\n')
            for i, pixels in enumerate(peer.images): (root/f'upload-{i:03}.bgra').write_bytes(pixels)
            shutil.copytree(root, destination)
            shutil.rmtree(root)
    report = dict(scope='host worker + modeled loopback transports; not packet replay or QNX execution',
                  worker_sha256=sha(executable.read_bytes()), profile_sha256=sha(profile.read_bytes()),
                  results=results)
    (out/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('executable', 'profile', 'out'): p.add_argument(arg, type=Path)
    args = p.parse_args(); run(*(getattr(args, k).resolve() for k in ('executable', 'profile', 'out')))
