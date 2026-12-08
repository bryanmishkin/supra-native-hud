#!/usr/bin/env python3
"""Package public 2.0.0 from the exact internal 2.3 artifacts; no car access.

Only the explicit application/menu allowlist is distributable here. Private
profiles, factory configurations, libraries and logs are never walked/copied.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

VERSION = '2.0.0'
INTERNAL = '2.3'
TAG = 'v2.0.0'
COMMON = (
    'libsupra-navigation-handoff-experimental.so',
    'supra-nav-start-qnx', 'supra-hmi-start-qnx',
    'supra-persistent-state-qnx', 'supra-startup-transaction-qnx',
    'supra-system-transaction-qnx',
)
CURRENT = ('supra-resident-qnx', 'supra-standalone-parked-qnx')
MENU = ('SupraV22Settings.manifest', 'SupraV22Settings.xml',
        'SupraV22Settings_ALL_Images.zip', 'SupraV22Settings_ALL_Texts.zip',
        'libSupraV22Settings.so')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Expected a regular file: ' + str(path))
    return path.read_bytes()


def package(repo, kit, source_hashes, output):
    if output.exists():
        raise ValueError('Refuse to overwrite release output')
    selection = json.loads(read(repo / 'docs/NEXT-DEPLOYMENT.json'))
    if selection['version'] != INTERNAL or not selection['permanently_enabled']:
        raise ValueError('Selected installed version is not accepted internal 2.3')
    for name in ('hud-upgrade/manifest.json', 'menu-upgrade/menu-install.json'):
        if sha(read(kit / name)) != selection['kit_identity'][name]:
            raise ValueError('Changed source package: ' + name)
    hud = json.loads(read(kit / 'hud-upgrade/manifest.json'))
    menu = json.loads(read(kit / 'menu-upgrade/menu-install.json'))
    if hud['candidate_version'] != INTERNAL or menu['instrumented']:
        raise ValueError('Unexpected or instrumented build')
    inputs = json.loads(read(source_hashes))
    if not inputs:
        raise ValueError('Missing production build provenance')
    for name, digest in inputs.items():
        p = Path(name)
        if p.is_absolute() or '..' in p.parts or sha(read(repo / p)) != digest:
            raise ValueError('Production source differs: ' + name)
    payload = {}
    executable = set()

    def add(name, path, digest=None, execute=False):
        data = read(path)
        if digest is not None and sha(data) != digest:
            raise ValueError('Artifact identity differs: ' + name)
        payload[name] = data
        if execute:
            executable.add(name)

    for name in COMMON:
        add('runtime/' + name, kit / 'hud-upgrade/v1' / name, hud['v1'][name], True)
    for name in CURRENT:
        if hud['v2'][name] != selection['candidate_binaries'][name]:
            raise ValueError('Selected binary differs: ' + name)
        add('runtime/' + name, kit / 'hud-upgrade/v2' / name, hud['v2'][name], True)
    for name in MENU:
        if menu['sha256'][name] != selection['candidate_menu'][name]:
            raise ValueError('Selected menu differs: ' + name)
        add('menu/SupraV22Settings/' + name, kit / 'menu-upgrade' / name,
            menu['sha256'][name], name.endswith('.so'))
    add('THIRD_PARTY_NOTICES.md', repo / 'THIRD_PARTY_NOTICES.md')
    add('vendor/nbt/LICENSE.md', repo / 'vendor/nbt/LICENSE.md')
    add('README.md', repo / 'docs/RELEASE-2.0.md')
    add('production-source-sha256.json', source_hashes)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
    manifest = {
        'format': 'supra-public-runtime-2', 'release_version': VERSION,
        'internal_version': INTERNAL, 'tag': TAG, 'source_commit': commit,
        'target': 'Reference 2026 GR Supra 3.0 Premium 6MT; NBTevo_T24081I; QNX 6.5 ARM32 LE',
        'geometry': [230, 36], 'binary_rebuild': False,
        'internal_names_preserved': True, 'production_source_inputs_verified': len(inputs),
        'scope': 'Application runtime and production menu only; target-specific installation inputs required',
        'sha256': {name: sha(data) for name, data in sorted(payload.items())},
    }
    payload['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    payload['SHA256SUMS'] = ''.join(sha(data) + '  ' + name + '\n'
                                   for name, data in sorted(payload.items())).encode()
    output.mkdir(parents=True)
    basename = 'Supra-HUD-2.0.0-Runtime'
    archive = output / (basename + '.zip')
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(payload.items()):
            info = zipfile.ZipInfo(basename + '/' + name, (2026, 12, 8, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if name in executable else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None or len(z.namelist()) != len(payload):
            raise ValueError('Archive integrity failed')
        for name, data in payload.items():
            if z.read(basename + '/' + name) != data:
                raise ValueError('Archive readback differs: ' + name)
    digest = sha(read(archive))
    (output / 'SHA256SUMS.txt').write_text(digest + '  ' + archive.name + '\n')
    result = {'archive': archive.name, 'sha256': digest, 'bytes': archive.stat().st_size,
              'files': len(payload), 'source_commit': commit, 'release_version': VERSION,
              'internal_version': INTERNAL, 'production_source_inputs_verified': len(inputs),
              'archive_readback_verified': True, 'application_components': len(COMMON) + len(CURRENT),
              'production_menu_files': len(MENU), 'private_inputs_included': False}
    (output / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kit', type=Path, required=True)
    p.add_argument('--source-hashes', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(package(Path(__file__).resolve().parents[1], a.kit,
                             a.source_hashes, a.output), indent=2))
