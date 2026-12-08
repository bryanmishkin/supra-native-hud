#!/usr/bin/env python3
"""Prepare a private, offline-only timing kit; no SSH or deployment commands.

Pins released 2.0 and the already built experimental workers. The plan uses
the existing manual direct-handoff contract, not the V1-only trial controller.
"""
import argparse,hashlib,json,shutil
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare(root,out):
    release=root/'outputs/v23-layouts-20261208/release/hud-upgrade'
    items={
        'released-2.0-qnx':(release/'v2/supra-standalone-parked-qnx','2c1a79453e2f95b54aae26ca9fcea8097a1d9b2e5f4d64946e9db218f1cfef48'),
        'fast-10-qnx':(root/'outputs/v24-timing-20261208/target/candidates/supra-rpm-timing-10-qnx','7d808539db22a3dd763ad7cf88b0f2ccc37f81772ccb4ae42ace5a942e6c9eaf'),
        'fast-5-qnx':(root/'outputs/v24-timing-20261208/target/candidates/supra-rpm-timing-5-qnx','26a3bb3262dbd7afea76ccb89f6e2c884a632e529906cd229c652c973bd703c6'),
        'supra-profile.bin':(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin','f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791')}
    for name,(p,h) in items.items():
        if sha(p)!=h:raise ValueError('Unexpected input: '+name)
    m=json.loads((release/'manifest.json').read_text())
    assert m['v2']['supra-standalone-parked-qnx']==items['released-2.0-qnx'][1]
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,(p,h) in items.items():
        shutil.copyfile(p,out/name);(out/name).chmod(0o600 if name.endswith('.bin') else 0o700)
        assert sha(out/name)==h
    prefs={'shift-rpm':b'1500\n','shift-enabled':b'on\n','steady':b'steady\n','flash':b'flash\n','style':b'1\n','color':b'0\n'}
    (out/'preferences').mkdir(mode=0o700)
    for name,data in prefs.items():(out/'preferences'/name).write_bytes(data);(out/'preferences'/name).chmod(0o600)
    cases=[dict(id='baseline-steady',binary='released-2.0-qnx',mode='steady'),
           dict(id='fast10-steady',binary='fast-10-qnx',mode='steady'),
           dict(id='fast5-steady',binary='fast-5-qnx',mode='steady'),
           dict(id='fast5-first-flash',binary='fast-5-qnx',mode='flash')]
    for c in cases:c.update(seconds=8,required_prior_cleanup=True,worker_option='--parked-v2-wide-combined-candidate')
    installed=dict(m['v1']);installed.update(m['v2'])
    plan=dict(format='supra-rpm-timing-session-1',offline_preparation=True,executed_on_target=False,
              installed_hashes=installed,installed_paths=m['paths'],permanent_enable_bytes='SUPRA-PERSISTENT-1\n',
              case_seconds_total=32,cases=cases,
              environment={'SUPRA_V22_SHIFT_RPM_FILE':'<owned-stage>/preferences/shift-rpm',
                'SUPRA_V22_SHIFT_ENABLED_FILE':'<owned-stage>/preferences/shift-enabled',
                'SUPRA_V2_SHIFT_MODE_FILE':'<owned-stage>/preferences/<case-mode>',
                'SUPRA_V23_STYLE_FILE':'<owned-stage>/preferences/style',
                'SUPRA_V23_COLOR_FILE':'<owned-stage>/preferences/color',
                'SUPRA_HUD_DISABLE_FILE':'/var/opt/supra-hud/v1/disabled',
                'SUPRA_V2_BOOST_ERRORS':'<owned-stage>/case-<id>-boost-errors.jsonl'},
              unset_environment=['SUPRA_HUD_BROKER_SOCKET','SUPRA_HUD_HEARTBEAT','SUPRA_V2_SHIFT_MODE'],
              required_journal='/tmp/supra-hud-v1/active.jsonl',
              direct_handoff='/tmp/supra-hud-v1/active.jsonl.handoff',
              phase_order=['collect surviving logs','read-only current health and full identity/menu/preferences/startup snapshot',
                'verify owned executable staging and target self-checks','cleanly stop installed resident once; preserve permanent enable',
                'four serial bounded cases with collection and verified cleanup after each','retrieve and verify all evidence',
                'owner normal restart once; verify released 2.0 health, preferences and permanent enable'],
              restore='No installed executable or preference replacement. Normal restart resumes unchanged permanently enabled 2.0.',
              refusals=['unknown installed bytes or activation/fault state','unverified target storage/execution or insufficient headroom',
                'uncertain worker outcome/cleanup','factory revocation or monitor loss','receipt-to-ACK >50 ms or input/heartbeat loss'],
              no_automatic_actions=['connect','upload','stop','restart','install','change startup','change permanent enable'],
              limitations=['Consumed sample timestamps do not record every DSI callback','No engine acquisition timestamp',
                'Worker ACK is not visible scanout','No physical 25/50ms claim without independent source and clock correlation',
                'Old --probe-factory-rpm prints at100ms and is not a fast-cadence recorder',
                'Old run_v2_validation.py is pinned to V1; do not bypass it or use it for this 2.0 baseline'])
    (out/'session.json').write_text(json.dumps(plan,indent=2)+'\n')
    files={str(p.relative_to(out)):{'sha256':sha(p),'size':p.stat().st_size} for p in out.rglob('*') if p.is_file()}
    (out/'manifest.json').write_text(json.dumps(dict(files=files),indent=2)+'\n')
    return dict(path=str(out),files=len(files),case_seconds=32,target_executed=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    print(json.dumps(prepare(a.workspace.resolve(),a.out.resolve())))
