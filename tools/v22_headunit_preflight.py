#!/usr/bin/env python3
"""Compare a retained native HMI runtime with the emulator's versioned inputs.

Read-only: this neither patches firmware nor qualifies a menu as working.
The report intentionally separates captured-binary identity from compatibility
with the emulator's coding, graphics and controller implementation.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(source, root, captured_hmi, captured_framework):
    hmi = root / 'opt/hmi/ID5'
    identities = []
    for relative, capture in [('bin/HmiMain3D', captured_hmi),
                              ('lib/libAppFramework.A.so', captured_framework)]:
        actual, retained = digest(hmi / relative), digest(capture)
        identities.append(dict(path=relative, staged=actual, captured=retained,
                               exact_match=actual == retained))

    tree = ast.parse((source / 'tools/archive-idrive-rootfs.py').read_text())
    constants = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], 'id', '')
            if name.endswith(('_PATH', '_SHA256')):
                try:
                    constants[name] = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    pass
    overlays = []
    for prefix in ('HMI_CODING', 'HMI_MAIN', 'HMI_RESOURCE_LIBRARY', 'HMI_VARIANTREGISTRY'):
        relative = constants[prefix + '_PATH']
        expected = constants[prefix + '_SHA256']
        actual = digest(root / relative)
        overlays.append(dict(path=relative, expected=expected, actual=actual,
                             compatible=expected == actual))

    module_path = source / 'tools/prepare-hmi-native-essl-map.py'
    spec = importlib.util.spec_from_file_location('retained_shader_validator', module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    shaders = {}
    for stage, name in [('vertex', 'hmi-vertex-map-v67.json'),
                        ('fragment', 'hmi-fragment-map-v112.json')]:
        manifest_path = source / 'tools/shaders/native-reconstructions' / name
        manifest = json.loads(manifest_path.read_text())
        if 'delta' in manifest['schema']:
            manifest = module.apply_map_delta(manifest, source)
        counts, rows = {}, []
        for entry in manifest['mappings']:
            relative = module.safe_relative(entry['asset_path'], 'shader')
            file = hmi / 'data/ro' / relative
            actual = digest(file) if file.is_file() else None
            expected = entry.get('shader_sha256')
            status = ('missing' if actual is None else 'unpinned' if expected is None
                      else 'match' if actual == expected else 'mismatch')
            counts[status] = counts.get(status, 0) + 1
            rows.append(dict(path=str(relative), expected=expected, actual=actual, status=status))
        shaders[stage] = dict(manifest_sha256=digest(manifest_path), counts=counts, rows=rows)
    return dict(schema='supra-native-hmi-preflight-v1', identities=identities,
                emulator_overlays=overlays, shaders=shaders,
                native_menu_loaded=False, native_menu_rendered=False,
                limitation='Static compatibility only. Native runtime evidence is separate.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('emulator-source', 'rootfs', 'captured-hmi', 'captured-framework', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Refusing to overwrite evidence: ' + str(args.output))
    report = inspect(args.emulator_source, args.rootfs, args.captured_hmi, args.captured_framework)
    with args.output.open('x') as output:
        json.dump(report, output, indent=2)
        output.write('\n')
    print(json.dumps(dict(exact_runtime=all(x['exact_match'] for x in report['identities']),
                          overlays=report['emulator_overlays'],
                          shaders={k: v['counts'] for k, v in report['shaders'].items()}), indent=2))


if __name__ == '__main__':
    main()
