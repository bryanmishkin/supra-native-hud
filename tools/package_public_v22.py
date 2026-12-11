#!/usr/bin/env python3
"""Publish the exact installed 2.4.6 pair/menu as 2.2.0; offline, no rebuild.

Copy only named application artifacts. Never walk the private installation kit.
"""
import argparse
import json
import posixpath
import re
import subprocess
import zipfile
from pathlib import Path

from package_public_v2 import COMMON, CURRENT, MENU, read, sha
from package_public_v21 import write_archive

PRIOR_SHA = '8629e626813f9b7ab320cf086a487784c6c7c13630fb6db69f6bbbf82348aaec'
KIT_MANIFEST_SHA = '886fb4ced588b082e3376ab3b213c5a30fb3bfa12a23fd0dff77feffbaa18a14'
PAIR_COMMIT = 'e04b746409422de748e760219607b7271c5044c9'
MENU_COMMIT = '95d0267a17299fc936ae07e3e0569d4c76bd9d0a'
PAIR = {
    'supra-resident-qnx': '6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b',
    'supra-standalone-parked-qnx': 'ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a',
}
MENU_HASHES = {
    'libSupraV22Settings.so': 'fecc51805e22c4e63b4977ca2439115ecec823371d546f0357f22ff8ab7d4d99',
    'SupraV22Settings_ALL_Texts.zip': 'ab2cc741258e1e50640513f6caa7e3a52e227898c112b3a8016011f31f0c44f3',
    'SupraV22Settings_ALL_Images.zip': 'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
    'SupraV22Settings.manifest': '97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
    'SupraV22Settings.xml': '575e4ee8fb75f1f7a9ead6202399e1423b5532a86cf8c57694c938066b8636b3',
}
SOURCE_MANIFEST_SHA = {
    # Filled from retained build receipts, not generated from today's checkout.
    'pair': 'c8f08790084650d11540478bac779f3d5b7512d40be9e256ab4ca7a5f00eded1',
    'menu': '14970d6b9fec811877f8ad6adb3ac8965fc32c33df380c6b7bc9e2d23315f6e9',
}


def verified_source(repo, path, commit, expected_count, required):
    identities = json.loads(read(path))
    if len(identities) != expected_count or not required <= set(identities):
        raise ValueError('Incomplete retained source receipt')
    for name, expected in identities.items():
        p = Path(name)
        if p.is_absolute() or '..' in p.parts:
            raise ValueError('Invalid source path')
        content = subprocess.check_output(['git', 'show', commit + ':' + name], cwd=repo)
        if sha(content) != expected:
            raise ValueError('Compiled source mismatch: ' + name)
    return identities


def documentation(repo, name):
    path = repo / 'docs' / name
    def link(match):
        target = match.group(1)
        if target.startswith(('#', 'https://', 'http://', 'mailto:')):
            return match.group(0)
        resolved = posixpath.normpath(posixpath.join('docs', target))
        return '](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/' + resolved + ')'
    return re.sub(r'\]\(([^)]+)\)', link, read(path).decode()).encode()


def package(repo, previous, kit, pair_sources, menu_sources, out):
    if out.exists():
        raise ValueError('Refuse existing release output')
    if sha(read(previous)) != PRIOR_SHA:
        raise ValueError('Not the verified public 2.1.1 archive')
    if sha(read(kit / 'manifest.json')) != KIT_MANIFEST_SHA:
        raise ValueError('Not the installed 2.4.6 transaction kit')
    hud = json.loads(read(kit / 'manifest.json'))
    if hud['v2'] != PAIR:
        raise ValueError('Installed pair differs')
    evidence = json.loads(read(repo / 'docs/evidence/rpm-display-installed-20261211.json'))
    machine = evidence['machine']
    if not (evidence['engineering_commit'] == PAIR_COMMIT and
            evidence['native_loader_self_check_passed'] and
            machine['owner_normal_restart_confirmed'] and
            machine['owner_hud_updating_factory_displays_normal'] and
            machine['machine_health']['machine_health_verified'] and
            machine['settings']['settings_unchanged'] and
            machine['settings']['permanent_startup_preserved']):
        raise ValueError('Missing installed-build acceptance')
    if (sha(read(pair_sources)) != SOURCE_MANIFEST_SHA['pair'] or
            sha(read(menu_sources)) != SOURCE_MANIFEST_SHA['menu']):
        raise ValueError('Retained source receipt identity differs')
    pair_inputs = verified_source(repo, pair_sources, PAIR_COMMIT, 9,
                                  {'tools/supra_standalone.cpp', 'tools/supra_resident.cpp'})
    menu_inputs = verified_source(repo, menu_sources, MENU_COMMIT, 73,
                                  {'tools/v2_native_settings.cpp', 'src/minimal_settings.inc',
                                   'tools/generate_minimal_menu.py'})
    payload = {}
    with zipfile.ZipFile(previous) as z:
        prefix = 'Supra-HUD-2.1.1-Runtime/'
        prior = json.loads(z.read(prefix + 'manifest.json'))
        for name in COMMON:
            key = 'runtime/' + name
            content = z.read(prefix + key)
            if sha(content) != prior['sha256'][key] or sha(content) != hud['v1'][name]:
                raise ValueError('Preserved installed component differs: ' + name)
            payload[key] = content
        for name in ('production-source-sha256.json', 'handoff-source-sha256.json',
                     'THIRD_PARTY_NOTICES.md', 'vendor/nbt/LICENSE.md'):
            content = z.read(prefix + name)
            if sha(content) != prior['sha256'][name]:
                raise ValueError('Prior provenance differs')
            key = 'provenance/2.1.1-' + name if name.endswith('.json') else name
            payload[key] = content
    for name in CURRENT:
        content = read(kit / 'v2' / name)
        if sha(content) != PAIR[name]:
            raise ValueError('Installed pair mismatch: ' + name)
        payload['runtime/' + name] = content
    for name in MENU:
        content = read(kit / 'unchanged-menu' / name)
        if sha(content) != MENU_HASHES[name]:
            raise ValueError('Installed menu mismatch: ' + name)
        payload['menu/SupraV22Settings/' + name] = content
    for name, source in [('README.md', 'RELEASE-2.2.md'), ('INSTALL.md', 'INSTALL-2.2.md'),
                         ('UPGRADE.md', 'UPGRADE-2.2.md')]:
        payload[name] = documentation(repo, source)
    payload['provenance/pair-source-receipt.json'] = read(pair_sources)
    payload['provenance/menu-source-receipt.json'] = read(menu_sources)
    metadata = dict(
        format='supra-public-runtime-2', release_version='2.2.0',
        internal_version='2.4.6-rpm-display', tag='v2.2.0',
        source_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip(),
        compiled_pair_source_commit=PAIR_COMMIT, compiled_menu_source_commit=MENU_COMMIT,
        unchanged_common_provenance={'release': 'v2.1.1', 'manifest': prior},
        source_receipt_files_verified={'pair': len(pair_inputs), 'menu': len(menu_inputs)},
        binary_rebuild=False, geometry=[230, 36], internal_names_preserved=True,
        native_worker_self_checks=True, owner_restart_confirmed=True,
        post_restart_machine_health_verified=True, road_endurance_proven=False,
        physical_end_to_end_latency_measured=False,
        scope='Exact installed pair, organized My Vehicle menu and preserved application support. '
              'Reference-target runtime only; a baseline-matched private installation kit is required.')
    out.mkdir(parents=True)
    result = write_archive(out, 'Supra-HUD-2.2.0-Runtime', payload,
                           {'runtime/' + n for n in COMMON + CURRENT} |
                           {'menu/SupraV22Settings/libSupraV22Settings.so'}, metadata)
    (out / 'SHA256SUMS.txt').write_text(result['sha256'] + '  ' + result['archive'] + '\n')
    report = dict(metadata, archive=result, pair=PAIR, menu=MENU_HASHES,
                  private_inputs_included=False, vehicle_access=False)
    (out / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('previous', 'kit', 'pair-sources', 'menu-sources', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(package(Path(__file__).resolve().parents[1], args.previous, args.kit,
                             args.pair_sources, args.menu_sources, args.output), indent=2))
