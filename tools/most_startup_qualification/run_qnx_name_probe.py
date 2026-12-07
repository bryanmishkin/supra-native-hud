"""Build and run a disposable QNX SDK x86 guest with no virtual network.
Only local Docker, existing licensed SDK/runtime image and NEW private outputs.
No live interface, vehicle connection, deployment or modification of a guest input.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

IMAGE = 'supra-qnx650-runtime-check:20261207'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).resolve().parent
    image = json.loads(subprocess.check_output(['docker', 'image', 'inspect', IMAGE]))[0]
    base = ['docker', 'run', '--rm', '--platform', 'linux/amd64', '--network', 'none',
            '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
            '--mount', f'type=bind,src={source},dst=/source,readonly',
            '--mount', f'type=bind,src={out},dst=/output', '--entrypoint', '/bin/sh', image['Id']]
    with (out/'build.log').open('xb') as log:
        subprocess.run(base+['/source/build_name_probe.sh'], stdout=log,
                       stderr=subprocess.STDOUT, check=True, timeout=60)
    cmd = ('timeout 15s qemu-system-i386 -accel tcg -m 96 -display none '
           '-serial stdio -monitor none -nic none '
           '-drive file=/output/qnx-name-floppy.img,format=raw,if=floppy,readonly=on '
           '-boot a')
    with (out/'runtime.log').open('xb') as log:
        result = subprocess.run(base+['-c', cmd], stdout=log,
                                stderr=subprocess.STDOUT, timeout=25)
    text = (out/'runtime.log').read_text()
    assert result.returncode == 124, 'Expected emulator timeout after guest test finished'
    for marker in ('RUNTIME sys=QNX release=6.5.0', 'CASE_DETACH_PASS status=0',
                   'CASE_CRASH_PASS status=9', 'QNX_NAME_PROBE_PASS', 'NAMESPACE_RUNTIME_END'):
        assert text.count(marker) == 1, (marker, text)
    assert text.count('DUPLICATE errno=17') == 2
    assert text.count('STAT result=0 errno=0') == 2
    assert text.count('STAT result=-1 errno=2') == 3
    files = {str(f.relative_to(out)): {'bytes': f.stat().st_size,
             'sha256': hashlib.sha256(f.read_bytes()).hexdigest()}
             for f in sorted(out.iterdir()) if f.is_file()}
    sources = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
               for f in source.iterdir() if f.is_file()}
    report = {'passed': True, 'docker_image_id': image['Id'],
              'guest': 'retained licensed QNX 6.5 SDK x86 kernel/libc',
              'network': 'Docker network none; QEMU no NIC', 'emulator_exit': result.returncode,
              'scope': 'Actual QNX name_attach/stat64/duplicate/detach/crash cleanup. Not exact installed ARM kernel, target scheduler, starter or full HU boot.',
              'files': files, 'source_sha256': sources}
    (out/'verification.json').write_text(json.dumps(report, indent=2)+'\n')
    print('QNX SDK namespace and crash cleanup checks passed (not a head-unit boot)')

if __name__ == '__main__':
    main()
