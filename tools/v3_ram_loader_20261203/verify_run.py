#!/usr/bin/env python3
"""Verify the isolated read-only paired observation, display cleanup and inputs."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--experiment', type=Path, required=True)
    args = parser.parse_args()
    scene = args.experiment / 'scene'
    state = json.loads((scene / 'loader-runtime-state.json').read_text())
    assert state['detached'] and state['pc'] == '0x19c588'
    values = {row['label']: row['values'] for row in state['reads']}
    assert values['loader_pages_cached_handle'] == ['0x0']
    # A live fallback is present. A zero primary slot is not failed name service.
    assert int(values['name_lookup_fallback_and_context'][0], 16) != 0
    assert values['name_lookup_fallback_and_context'][1] == '0x0'
    for label in ('loadertext_descriptor', 'download_descriptor', 'download_region_descriptor'):
        assert values[label][3] == '0x0'
    result = {}
    for display in ('hud', 'cluster'):
        before = Image.open(scene / f'baseline-{display}.png').convert('RGB')
        after = Image.open(scene / f'final-cleared-{display}.png').convert('RGB')
        assert before.size == after.size
        changed = sum(pixel != (0, 0, 0) for pixel in ImageChops.difference(before, after).getdata())
        assert changed == 0, (display, changed)
        result[display] = dict(size=before.size, changed_pixels=changed)
    checks = json.loads((args.experiment / 'originals.json').read_text())
    assert len(checks) == 8
    for row in checks:
        for directory in (args.workspace / 'outputs/hud-full-emulator-008/supra-mid',
                          args.experiment / 'work/supra-mid'):
            assert digest(directory / row['name']) == row['sha256'], directory / row['name']
    report = json.loads((scene / 'combined-report.json').read_text())
    assert report['cleanup_ack'] and not report['errors']
    shutdown = json.loads((scene / 'combined-exit.json').read_text())
    assert shutdown['boot'] == 0 and shutdown['stopped_after_test']
    result.update(eight_original_and_isolated_hashes_unchanged=True, cleanup_ack=True,
                  initialized_lookup_fallback_present=True,
                  named_loader_server_registration='not established by these reads')
    (scene / 'cleanup-verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
