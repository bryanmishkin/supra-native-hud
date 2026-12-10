#!/usr/bin/env python3
"""Build and test the isolated minimal HUD renderer on the host, offline."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def run(output):
    root = Path(__file__).resolve().parents[1]
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    pixels = output / 'pixels'
    pixels.mkdir()
    flags = ['-std=c++98', '-Wall', '-Wextra', '-Werror',
             '-DSUPRA_V22', '-DSUPRA_V23', '-DSUPRA_V24',
             '-DSUPRA_MINIMAL_HUD', '-Isrc']
    sources = ['src/hud_core.cpp', 'src/tach_bitmap.cpp',
               'tests/test_minimal_hud.cpp']
    commands = []
    for name, extra in [('optimized', ['-O2']),
                        ('sanitized', ['-O1', '-g', '-fsanitize=address,undefined',
                                       '-fno-omit-frame-pointer'])]:
        binary = output / ('test-' + name)
        build = ['c++'] + flags + extra + sources + ['-o', str(binary)]
        execute = [str(binary)] + ([str(pixels)] if name == 'optimized' else [])
        for stage, command in [('build', build), ('run', execute)]:
            commands.append(command)
            with (output / (name + '-' + stage + '.stdout')).open('w') as out, \
                 (output / (name + '-' + stage + '.stderr')).open('w') as err:
                subprocess.run(command, cwd=root, stdout=out, stderr=err, check=True)
    inputs = list((root / 'src').glob('*')) + [root / sources[-1], Path(__file__).resolve()]
    hashes = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in inputs if p.is_file()}
    result = dict(scope='Host renderer and simulated values only; no target execution',
                  commands=commands, source_sha256=hashes, passed=True)
    (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print('Optimized and sanitized minimal HUD checks passed. Output: ' + str(output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New private output directory; refuses overwrite')
    run(parser.parse_args().output)
