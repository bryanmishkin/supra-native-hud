#!/usr/bin/env python3
"""Run the vendor's documented installation-linking tool in a disposable container.

This neither modifies executables nor creates compatibility/entitlement metadata.
The supplied compiler is a host-companion experiment, not an ARM toolchain claim.
"""
import hashlib
import argparse
import json
import os
from pathlib import Path
import subprocess
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(path):
    return {str(p.relative_to(path)): sha(p) for p in path.rglob('*') if p.is_file()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    out = args.out
    out.mkdir(exist_ok=False)
    ide = Path('/tmp/client-home/ide')
    compiler = Path('/evidence/compiler-source/tools')
    manifest = json.loads(Path('/evidence/compiler-source-manifest.json').read_text())
    assert manifest['passed'] and not manifest['errors'] and len(manifest['files']) == 3238
    assert not (compiler / 'config/license.cfg').exists()
    assert sha(ide / 'gcomplink.exe') == '3ca0f0e8382e14bb0a632bbf257d982c9c72a4892ba07f268b72bb267940bec8'
    assert os.environ.get('DISPLAY')
    before = inventory(ide)
    command = ['/usr/lib/wine/wine', str(ide / 'gcomplink.exe'),
               'Z:\\tmp\\client-home\\ide', 'Z:\\evidence\\compiler-source\\tools']
    started = time.monotonic()
    (out / 'source.py').write_bytes(Path(__file__).read_bytes())
    error, code = None, None
    with (out / 'console.log').open('xb') as f:
        try:
            result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=f,
                                    stderr=subprocess.STDOUT, timeout=45, close_fds=True)
            code = result.returncode
        except subprocess.TimeoutExpired as e:
            error = str(e)
    after = inventory(ide)
    changes = [{'path': k, 'before': before.get(k), 'after': after.get(k)}
               for k in sorted(set(before) | set(after)) if before.get(k) != after.get(k)]
    assert not any(x['path'].endswith(('.exe', '.dll', '.so')) for x in changes)
    report = {'argv': command, 'returncode': code, 'error': error,
              'seconds': time.monotonic() - started, 'changed_files': changes,
              'before': before, 'after': after,
              'source_sha256': sha(Path(__file__)),
              'scope': 'Normal gcomplink; no compiler execution, licensing override or receiver connection'}
    (out / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
    (out / 'source.py').write_bytes(Path(__file__).read_bytes())
    for entry in changes:
        path = ide / entry['path']
        if path.exists():
            dest = out / 'changed' / entry['path']
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(path.read_bytes())
    print(json.dumps({k: v for k, v in report.items() if k not in ('before', 'after')}))


if __name__ == '__main__':
    main()
