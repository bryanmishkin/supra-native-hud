"""Apply a verified build only to a fresh, isolated emulator copy."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare(workspace, build, experiment):
    root, build, experiment = (Path(p).resolve() for p in (workspace, build, experiment))
    source = root / 'outputs/hud-full-emulator-008/supra-mid'
    if experiment.exists():
        raise ValueError('Experiment destination must be new')
    if source == experiment or source in experiment.parents:
        raise ValueError('Destination must be outside original emulator')
    manifest = json.loads((build / 'patches.json').read_text())
    original = root / 'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
    if digest(original) != manifest['source_sha256']:
        raise ValueError('Exact native code identity mismatch')
    baseline = json.loads((root / 'outputs/v3-testbmp-runtime-h-2026-12-02/asset-substitution.json').read_text())
    original_files = []
    for name, hashes in baseline['files'].items():
        path = source / name
        if digest(path) != hashes['source']:
            raise ValueError('Original emulator identity mismatch: ' + name)
        original_files.append(dict(path=str(path), sha256=hashes['source']))
    destination = experiment / 'work/supra-mid'
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns('out', 'run'))
    image = destination / 'full.bin'
    data = bytearray(image.read_bytes())
    before = hashlib.sha256(data).hexdigest()
    for patch in manifest['patches']:
        offset = int(patch['address'], 16) + 0x8ff0000
        old, new = bytes.fromhex(patch['before']), bytes.fromhex(patch['after'])
        if len(old) != len(new) or data[offset:offset + len(old)] != old:
            raise ValueError('Patch identity/length mismatch: ' + patch['address'])
        data[offset:offset + len(new)] = new
    image.write_bytes(data)
    receipt = dict(scope='Isolated emulator research only; not vehicle deployment',
                   build=str(build), before=before, after=digest(image),
                   original_files=original_files)
    (experiment / 'patch-application.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', type=Path, required=True)
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--experiment', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(prepare(a.workspace, a.build, a.experiment), indent=2))
