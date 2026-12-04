#!/usr/bin/env python3
"""Audit saved client startup evidence; an exit code of zero is not a connection."""
import argparse
import hashlib
import json
from pathlib import Path

from probe_client_startup import EXPECTED


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(root):
    package = root / 'owner-package'
    manifest = json.loads((package / 'source_manifest.json').read_text())
    rows = manifest['software_and_config_files']
    assert len(rows) == 57
    assert manifest['commit'] == '5f187e829b5fa854934572e31937692566c75c01'
    remote_files = {'tools/' + item['name']: item['sha']
                    for item in json.loads((root / 'github-tools-contents.json').read_text())
                    if item['type'] == 'file'}
    for category in ('defaults', 'config'):
        tree = json.loads((root / ('github-%s-tree.json' % category)).read_text())
        assert not tree.get('truncated')
        remote_files.update({'tools/' + category + '/' + item['path']: item['sha']
                             for item in tree['tree'] if item['type'] == 'blob'})
    for row in rows:
        path = Path(row['path'])
        assert not path.is_absolute() and '..' not in path.parts
        raw = (package / path).read_bytes()
        assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == row['git_blob_sha1']
        assert remote_files[row['path']] == row['git_blob_sha1']
    assert sha((package / 'tools/rtserv2.exe').read_bytes()) == EXPECTED
    remote = json.loads((root / 'github-identity-verification.json').read_text())
    assert remote['passed'] and remote['independent_remote_tree_checks'] == 57
    run = root / 'measured-connect-persistent-display'
    result = json.loads((run / 'result.json').read_text())
    assert result['source_sha256'] == sha((run / 'probe-source.py').read_bytes())
    assert result['client_sha256'] == EXPECTED and result['client_unchanged']
    assert result['error'] is None and not result['limit_reached']
    assert result['mode'] == 'connect' and result['target_replies_sent'] == 0
    assert result['inert_endpoint'][0] == '127.0.0.1'
    assert result['argv'][-2:] == ['-udp', '127.0.0.1:%d' % result['inert_endpoint'][1]]
    assert sorted(n for n, flags in result['interfaces'].items() if flags & 1) == ['lo']
    assert len(result['routes'].splitlines()) == 1
    assert 15 <= result['elapsed'] < 20
    assert result['records'] == [] and result['datagram_count'] == 0
    raw = (run / 'console.log').read_bytes()
    assert len(raw) == result['log_bytes']
    assert b'Distribution Linkage Error' in raw
    assert b'not linked to a MULTI Compiler installation' in raw
    config = json.loads((root / 'container-hostconfig.json').read_text())
    assert config['NetworkMode'] == 'none' and 'ALL' in config['CapDrop']
    assert config['Privileged'] is False
    return {'passed': True, 'packaged_files_verified': len(rows),
            'client_runs': True, 'connection_attempt_reached_target': False,
            'target_datagrams_observed': 0, 'normal_installation_linkage_missing': True,
            'license_checkout_tested': False, 'receiver_compatibility_tested': False,
            'application_load_tested': False, 'v3_activation_tested': False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    result = verify(args.evidence.resolve())
    with args.out.open('x') as f:
        f.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
