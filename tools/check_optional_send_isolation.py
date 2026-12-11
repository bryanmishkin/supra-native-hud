#!/usr/bin/env python3
"""Reproduce the optional-sender candidate offline; loopback fixtures run serially.

Uses existing private profile and RPM pixel references. Does not build or run a
vehicle installer, open a live interface, or change a release/build default.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('profile','reference','out'):p.add_argument('--'+k,type=lambda x:Path(x).resolve(),required=True)
    a=p.parse_args();repo=Path(__file__).resolve().parents[1]
    if a.out==repo or repo in a.out.parents:p.error('Private output must be outside checkout')
    a.out.mkdir(parents=True,exist_ok=False)
    inputs={str(a.profile):sha(a.profile),str(a.reference):sha(a.reference)}
    source={str(f.relative_to(repo)):sha(f) for folder in ('src','tools','tests','vendor/nbt/src','environment')
            for f in (repo/folder).rglob('*') if f.is_file() and f.suffix in ('.cpp','.hpp','.inc','.py','.sh')}
    manifest=dict(base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),
                  scope='Host processes + modeled DSI + loopback display; no native service admission or physical scanout',
                  inputs=inputs,sources=source,runs=[])
    def run(name,cmd):
        (a.out/(name+'-command.json')).write_text(json.dumps(cmd,indent=2)+'\n')
        env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')};start=time.monotonic()
        with (a.out/(name+'.stdout')).open('wb') as so,(a.out/(name+'.stderr')).open('wb') as se:
            r=subprocess.run(cmd,cwd=repo,env=env,stdout=so,stderr=se,timeout=240)
        manifest['runs'].append(dict(name=name,exit_code=r.returncode,seconds=time.monotonic()-start))
        (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(name,r.returncode,flush=True);r.check_returncode()
    run('diagnostic-regressions',[sys.executable,'tools/check_diagnostic_isolation.py','--profile',str(a.profile),'--out',str(a.out/'regression')])
    run('roles-build',['c++','-std=gnu++98','-Wall','-Wextra','-Werror','-pthread','-Isrc','-Ivendor/nbt/src',
         '-DSUPRA_V22','-DSUPRA_FACTORY_RPM_FAST','-DSUPRA_FACTORY_RPM_POLL_MS=10','-DSUPRA_FACTORY_DIAGNOSTICS',
         '-DSUPRA_DIAGNOSTIC_ISOLATION','tests/test_optional_feed_roles.cpp','-o',str(a.out/'roles')])
    run('roles',[str(a.out/'roles')])
    run('optional-cases',[sys.executable,'tests/optional_sender_isolation.py','--worker',str(a.out/'regression/worker'),
         '--control',str(a.out/'regression/control'),'--profile',str(a.profile),'--reference',str(a.reference),'--out',str(a.out/'optional')])
    run('fresh-cache',[sys.executable,'tests/test_rpm_cache_deadline.py','--out',str(a.out/'fresh-cache')])
    run('display-recovery',[sys.executable,'tests/display_recovery_worker.py','--isolated','--worker',str(a.out/'regression/worker'),
         '--profile',str(a.profile),'--out',str(a.out/'display')])
    assert all(sha(Path(n))==h for n,h in inputs.items())
    assert all(sha(repo/n)==h for n,h in source.items())
    manifest['inputs_unchanged']=True
    manifest['artifacts']={str(f.relative_to(a.out)):sha(f) for f in a.out.rglob('*') if f.is_file() and f!=a.out/'manifest.json'}
    (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':main()
