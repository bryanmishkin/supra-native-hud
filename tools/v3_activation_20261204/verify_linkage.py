#!/usr/bin/env python3
"""Audit the observed vendor linkage and subsequent normal license failure.

This verifies saved evidence only. It never runs a vendor executable, contacts a
target, or interprets the host result as receiver compatibility.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

from probe_client_startup import EXPECTED

REVISION = '5f187e829b5fa854934572e31937692566c75c01'
REDIRECT = b'Z:\\evidence\\compiler-source\\tools'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def verify_run(result, raw, source, duration):
    assert result['source_sha256'] == sha(source)
    assert result['client_sha256'] == EXPECTED and result['client_unchanged']
    assert result['error'] is None and not result['limit_reached']
    assert result['mode'] == 'connect' and result['target_replies_sent'] == 0
    assert result['inert_endpoint'][0] == '127.0.0.1'
    assert result['argv'][-2:] == ['-udp', '127.0.0.1:%d' % result['inert_endpoint'][1]]
    assert sorted(n for n, flags in result['interfaces'].items() if flags & 1) == ['lo']
    assert len(result['routes'].splitlines()) == 1
    assert duration <= result['elapsed'] < duration + 5
    assert result['records'] == [] and result['datagram_count'] == 0
    assert result['returncode_before_cleanup'] == result['returncode_after_cleanup'] == 1
    assert len(raw) == result['log_bytes']
    assert b'No licenses available for rtserv' in raw
    assert b'Distribution Linkage Error' not in raw
    assert b'GHS_LMHOST = N/A' in raw and b'GHS_LMPORT = N/A' in raw


def verify(root, prior):
    manifest = json.loads((root / 'compiler-source-manifest.json').read_text())
    tree = json.loads((prior / 'github-compiler-tree.json').read_text())
    assert not tree.get('truncated')
    assert tree['sha'] == manifest['compiler_tree'] == 'f0793b88e5d34824f59f9c7995a1df154df74d66'
    assert manifest['revision'] == REVISION and manifest['passed'] and not manifest['errors']
    assert manifest['excluded'] == ['tools/config/license.cfg']
    wanted = {x['path']: x for x in tree['tree'] if x['type'] == 'blob'
              and x['path'].startswith('tools/') and x['path'] not in manifest['excluded']}
    rows = {x['path']: x for x in manifest['files']}
    assert len(rows) == len(manifest['files']) == 3238 and rows.keys() == wanted.keys()
    total = 0
    for name, row in rows.items():
        path = Path(name)
        assert not path.is_absolute() and '..' not in path.parts
        raw = (root / 'compiler-source' / path).read_bytes()
        assert len(raw) == row['bytes'] == wanted[name]['size']
        assert sha(raw) == row['sha256']
        assert blob(raw) == row['git_blob_sha1'] == wanted[name]['sha']
        total += len(raw)
    assert total == 668874730
    assert not (root / 'compiler-source/tools/config/license.cfg').exists()

    about = (root / 'ide-about').read_bytes()
    about_source = json.loads((root / 'ide-about-source.json').read_text())
    assert blob(about) == about_source['git_blob_sha1'] == 'c8f1570c2d156f335f4f5a8fdcac929fcec5a66e'
    assert sha(about) == about_source['sha256']
    link = root / 'linkage-confirmed'
    report = json.loads((link / 'result.json').read_text())
    assert report['source_sha256'] == sha((link / 'source.py').read_bytes())
    # The dialog performed the change, but the observed GUI process timed out.
    assert report['returncode'] is None and 'timed out' in report['error']
    assert report['changed_files'] == [{'path': '.redirect_tools', 'before': None,
                                       'after': sha(REDIRECT)}]
    assert (link / 'changed/.redirect_tools').read_bytes() == REDIRECT
    before = report['before']
    assert report['after'] == dict(before, **{'.redirect_tools': sha(REDIRECT)})
    packaged = json.loads((prior / 'owner-package/source_manifest.json').read_text())
    expected = {str(Path(x['path']).relative_to('tools')): x['sha256']
                for x in packaged['software_and_config_files']}
    expected['.about'] = sha(about)
    assert before == expected
    with tarfile.open(root / 'linked-ide.tar') as archive:
        files = {str(Path(m.name).relative_to('ide')): sha(archive.extractfile(m).read())
                 for m in archive.getmembers() if m.isfile()}
    assert files == report['after'] and files['rtserv2.exe'] == EXPECTED

    for name, duration in [('linked-connect', 15), ('linked-connect-30', 30)]:
        run = root / name
        verify_run(json.loads((run / 'result.json').read_text()),
                   (run / 'console.log').read_bytes(),
                   (run / 'probe-source.py').read_bytes(), duration)
    config = json.loads((root / 'container-hostconfig.json').read_text())
    assert config['NetworkMode'] == 'none' and 'ALL' in config['CapDrop']
    assert config['Privileged'] is False
    return {'passed': True, 'compiler_files_verified': len(rows), 'compiler_bytes': total,
            'ide_files_verified': len(files), 'normal_linkage_created': True,
            'gcomplink_clean_exit': False, 'license_failure_runs': 2,
            'target_datagrams_observed': 0, 'receiver_compatibility_tested': False,
            'arm_compiler_qualified': False, 'application_load_tested': False,
            'v3_activation_tested': False}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--prior', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    result = verify(args.evidence.resolve(), args.prior.resolve())
    with args.out.open('x') as output:
        output.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
