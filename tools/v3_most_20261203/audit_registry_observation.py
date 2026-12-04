"""Read the original registry observation without turning it into wire evidence.

No network access, requests, reconstruction, destination selection or installation.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCE = Path('outputs/most-canvas-live-2026-11-19/most-baseline/observer.stdout')
SHA = '0816d3c7c2e021dceb7071ceac7ee57ce158f930e10bf222891e98bf31270e8e'


def audit(root=ROOT):
    data = (root / SOURCE).read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA, 'unexpected retained observation'
    observations = [(i, json.loads(line)) for i, line in enumerate(data.decode().splitlines(), 1)
                    if line.startswith('{"schema":2')]
    assert len(observations) == 1
    line, d = observations[0]
    assert len(d['snapshots']) == 1 and len(d['snapshots'][0]) == 112
    master = [r for r in d['snapshots'][0] if r['key'] == 0x0200]
    assert master == [{'address': 0x1001, 'key': 0x0200}]
    drawing = [r for r in d['snapshots'][0] if r['key'] >> 8 in (0x81, 0x82)]
    assert not drawing and d['hud_commands_sent'] == 0
    return dict(
        source=str(SOURCE), sha256=SHA, json_line=line,
        evidence_category='original historical DSI attribute observation; not original SocketIPC/A01 bytes',
        elapsed_ms=d['elapsed_ms'], self_address=d['self_address'],
        snapshot_count=len(d['snapshots']), entry_count=112,
        historical_networkmaster_rows=master, observed_drawing_rows=drawing,
        headers=len(d['headers']), message_count=d['message_count'],
        networkmaster_headers=[h for h in d['headers'] if h['fblock'] == 2],
        dropped_snapshots=d['dropped_snapshots'], dropped_headers=d['dropped_headers'],
        payloads_captured=d['payloads_captured'], commands_sent=d['hud_commands_sent'],
        current_address_established=False, fresh_registry_reply_established=False,
        startup_history_established=False, provider_absence_established=False,
        limitations=[
            'Historical 0200→1001 is independently observed, not inferred from fixture source1001.',
            'A current request must derive its destination from current native state, not this historical constant.',
            'Observer headers omit transmission/variant fields and payload; aggregation loses individual reply ordering.',
            'No NetworkMaster reply header is present; a registry attribute is not proof of a fresh remote Get reply.',
            'The repository Client::send guard permits destinations0100..0fff, so rejects historical1001; this is not native DSI validation.',
            'No current-state or transient-startup absence claim follows from this finite cached snapshot.'
        ])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', required=True, type=Path)
    args = p.parse_args()
    result = audit()
    with args.out.open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(json.dumps({'report': str(args.out), 'historical_master': result['historical_networkmaster_rows'],
                      'current_address_established': False, 'fresh_registry_reply_established': False}))
