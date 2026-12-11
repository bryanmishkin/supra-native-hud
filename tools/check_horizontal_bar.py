#!/usr/bin/env python3
"""Offline renderer/menu checks and exact preview reproduction. No vehicle I/O."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=lambda x:Path(x).resolve())
    p.add_argument('--mock-raw',type=Path,help='Original approved comparison BGRA files for exact equality')
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    root=Path(__file__).resolve().parents[1];results=[]
    def run(name,cmd):
        with (a.out/(name+'.stdout')).open('w') as so,(a.out/(name+'.stderr')).open('w') as se:
            r=subprocess.run(cmd,cwd=root,stdout=so,stderr=se)
        results.append(dict(name=name,command=cmd,exit_code=r.returncode))
        (a.out/'checks.json').write_text(json.dumps(results,indent=2)+'\n')
        r.check_returncode();print(name,'passed',flush=True)
    flags=['c++','-std=c++98','-Wall','-Wextra','-Werror','-Isrc','-DSUPRA_V22','-DSUPRA_V23','-DSUPRA_V24','-DSUPRA_MINIMAL_HUD']
    for name,source in [('horizontal','tests/test_horizontal_bar.cpp'),('minimal','tests/test_minimal_hud.cpp')]:
        run('build-'+name,flags+['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','src/hud_core.cpp','src/tach_bitmap.cpp',source,'-o',str(a.out/name)])
        run(name,[str(a.out/name)])
    run('build-native-callbacks',flags+['tests/test_minimal_native_settings.cpp','-o',str(a.out/'native-callbacks')])
    run('native-callbacks',[str(a.out/'native-callbacks')])
    for name in ('test_organized_menu.py','test_minimal_menu_bridge.py'):
        run(name,[sys.executable,str(root/'tests'/name)])
    run('build-preview',flags+['-O2','src/hud_core.cpp','tools/horizontal_bar_preview.cpp','-o',str(a.out/'preview')])
    raw=a.out/'raw';raw.mkdir();run('preview',[str(a.out/'preview'),str(raw)])
    if a.mock_raw:
        before=sorted(a.mock_raw.glob('*.bgra'));assert len(before)==406
        for old in before:assert old.read_bytes()==(raw/old.name).read_bytes(),old.name
        print('All 406 images exactly match approved mock pixels',flush=True)
    manifest={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ('src','tools','tests') for p in (root/folder).rglob('*') if p.is_file() and p.suffix in ('.cpp','.hpp','.inc','.py')}
    (a.out/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':main()
