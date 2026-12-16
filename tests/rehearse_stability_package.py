#!/usr/bin/env python3
"""Pinned paired upgrade/rollback on real host files; no vehicle I/O.

Process stop/health, runtime library identity and mount status are modeled.
Production package validation, file transactions and preservation checks execute.
"""
import argparse,json,shutil,subprocess,sys,tempfile,hashlib
from pathlib import Path
from rehearse_ramp_package import Disk
from v2_upgrade import Upgrade,load,ROOT,STATE,TOKENS,NAMES,MARK
from v241_menu_verify import UnchangedMenu
from v24_menu_upgrade import DEST,FILES
from stability_upgrade_contract import FORMAT
from rpm_display_upgrade_contract import FORMAT as RPM_DISPLAY_FORMAT
from frame_stability_upgrade_contract import FORMAT as FRAME_FORMAT

from recovery_records_upgrade_contract import FORMAT as RECORD_FORMAT

def run(kit,out,preferences):
    m=load(kit);assert m['format'] in (FORMAT,RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT)
    if m['format'] in (RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
        from recovery_menu_verify import UnchangedMenu as Companion
    else:Companion=UnchangedMenu
    out.mkdir(parents=True,exist_ok=False);base=out/'baseline';b=Disk(base)
    for n,p in m['paths'].items():b.p(p).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(kit/'v1'/n,b.p(p))
    b.p(ROOT+'/enabled').write_bytes(TOKENS['enabled']);b.p(STATE).mkdir(parents=True)
    b.p(STATE+'/acceptance.json').write_text(json.dumps(dict(worker_running=True,quarantined=False,available=True,worker_starts=1,uptime_ms=1000)))
    b.p(STATE+'/heartbeat').write_text('1010');b.p(STATE+'/active.jsonl').write_text('{"sample_ms":1000}\n')
    prefs=json.loads(preferences.read_text())['preferences']
    for n,value in prefs.items():
        if value is not None:b.p(ROOT+'/'+n).write_bytes(bytes.fromhex(value))
    b.p(DEST).mkdir(parents=True)
    for n in FILES:shutil.copyfile(kit/'unchanged-menu'/n,b.p(DEST+'/'+n))
    def pair(d):
        u=Upgrade(d,kit);menu=Companion(d,kit/'unchanged-menu',u);menu.runtime=lambda:None
        return u,menu
    protected=[p for n,p in m['paths'].items() if n not in NAMES or m['v1'][n]==m['v2'].get(n)]+[ROOT+'/enabled']+[ROOT+'/'+n for n,v in prefs.items() if v is not None]+[DEST+'/'+n for n in FILES]
    b.protect(protected);u,menu=pair(b);u.stage_files();u.freeze()
    def forward(u,menu):u.switch('v2');u.activate(menu)
    def backward(u,menu):u.restore(menu)
    result={'scope':__doc__,'manifest_sha256':hashlib.sha256((kit/'manifest.json').read_bytes()).hexdigest(),'cases':[]}
    for branch in ('forward','rollback'):
        source=base
        if branch=='rollback':
            source=out/'rollback-start';shutil.copytree(base,source);d=Disk(source);d.protect(protected);u,menu=pair(d);forward(u,menu);u.freeze()
        action=forward if branch=='forward' else backward
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            target=Path(tmp)/'live';shutil.copytree(source,target);d=Disk(target);d.protect(protected);u,menu=pair(d);action(u,menu);count=d.writes
        for when in ('before','after'):
            for cut in range(1,count+1):
                with tempfile.TemporaryDirectory(dir=out) as tmp:
                    target=Path(tmp)/'live';shutil.copytree(source,target);d=Disk(target);d.protect(protected);u,menu=pair(d);d.cut=cut;d.when=when
                    try:action(u,menu)
                    except OSError as e:interruption=str(e)
                    else:raise AssertionError('interruption was not exercised')
                    assert d.read(ROOT+'/enabled')==TOKENS['enabled'] and not d.exists(ROOT+'/armed')
                    d.cut=None
                    if d.exists(ROOT+'/disabled'):action(u,menu)
                    elif branch=='forward':u.activate(menu)
                    u.verify('v2' if branch=='forward' else 'v1');menu.original(DEST);d.check_protected()
                    assert not d.exists(ROOT+'/disabled')
                    for n,v in prefs.items():
                        if v is None:assert not d.exists(ROOT+'/'+n)
                    result['cases'].append(dict(branch=branch,when=when,cut=cut,interruption=interruption,recovered=True))
    # A later rollback must preserve choices made AFTER the upgrade, including
    # newly created settings that were absent in the installation snapshot.
    later={'dashboard-mode':b'off\n','shift-mode':b'steady\n','shift-rpm':b'6800\n',
           'shift-light-enabled':b'off\n','dashboard-style':b'8\n','tach-color':b'9\n',
           'display-profile-v21':b'SUPRA-DISPLAY-21\ncolor=8\nslots=9,8,7,6,4\nwarnings=3,5,6\n',
           'minimal-display':b'SUPRA-MINIMAL-1\nbrightness=75\ncolors=6,12,6\nlimit_mph=75\nhalf_ms=1000\npulses=3\n'}
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        target=Path(tmp)/'live';shutil.copytree(base,target);d=Disk(target);u,menu=pair(d);forward(u,menu)
        for name,data in later.items():d.p(ROOT+'/'+name).write_bytes(data)
        d.protect(list(set(protected+[ROOT+'/'+name for name in later])));u.freeze();backward(u,menu)
        u.verify('v1');menu.original(DEST);d.check_protected()
        assert all(d.read(ROOT+'/'+name)==data for name,data in later.items())
        assert d.read(ROOT+'/enabled')==TOKENS['enabled'] and not d.exists(ROOT+'/armed')
    refusals=[]
    for name in NAMES+('libsupra-navigation-handoff-experimental.so',):
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            target=Path(tmp)/'live';shutil.copytree(base,target);d=Disk(target);u,menu=pair(d);d.p(m['paths'][name]).write_bytes(b'unexpected installed bytes')
            try:u.switch('v2')
            except ValueError:pass
            else:raise AssertionError('unrecognized baseline accepted')
            assert d.writes==0;refusals.append(name)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        target=Path(tmp)/'live';shutil.copytree(base,target);d=Disk(target);u,menu=pair(d);d.p(ROOT+'/disabled').write_bytes(b'existing fault')
        try:forward(u,menu)
        except ValueError:pass
        else:raise AssertionError('existing fault cleared')
        assert d.writes==0
    plans=[]
    for phase in ('preflight','activate','rollback'):
        c=subprocess.run([sys.executable,str(kit/'tools/v2_upgrade.py'),phase,'--kit',str(kit),'--menu-package',str(kit/'unchanged-menu')],cwd=out,capture_output=True,text=True,check=True);plans.append(c.stdout)
    result.update(passed=True,interruption_cases=len(result['cases']),protected_files=len(protected),later_owner_settings_preserved=list(later),unknown_baseline_refusals=refusals,foreign_fault_refused=True,packaged_offline_plans=plans,vehicle_connected=False)
    (out/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='cases'}))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('kit','out','preferences'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
    a=p.parse_args();run(a.kit,a.out,a.preferences)
