#!/usr/bin/env python3
"""Focused offline application tests; refuses existing output, retains failures.

Native notification serialization/admission is intentionally not implemented.
All provider callbacks and renderer endpoints here are test fixtures.
"""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--profile',type=lambda s:Path(s).resolve(),required=True)
    p.add_argument('--output',type=lambda s:Path(s).resolve(),required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);original=sha(a.profile);receipt=[]
    def step(name,cmd):
        r=subprocess.run(list(map(str,cmd)),cwd=ROOT,capture_output=True,text=True,timeout=120)
        (a.output/(name+'.stdout')).write_text(r.stdout);(a.output/(name+'.stderr')).write_text(r.stderr)
        receipt.append(dict(name=name,command=list(map(str,cmd)),returncode=r.returncode))
        (a.output/'commands.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(name,r.returncode,flush=True)
        if r.returncode:raise RuntimeError(name+': '+r.stderr[-1600:])
    base=['c++','-std=gnu++98','-Wall','-Wextra','-Werror','-pthread','-Ivendor/nbt/src','-Isrc']
    fast=['-DSUPRA_FACTORY_RPM_FAST','-DSUPRA_FACTORY_RPM_POLL_MS=10']
    views=['-DSUPRA_V22','-DSUPRA_V23','-DSUPRA_V24','-DSUPRA_MINIMAL_HUD']
    research=['-DSUPRA_TEST','-DSUPRA_FACTORY_NOTIFICATION_RESEARCH']
    tests=[('sport-feed',['-DSUPRA_V22'],'tests/test_factory_sport_feed.cpp',[]),
           ('fast-rpm',['-DSUPRA_V22']+fast,'tests/test_fast_factory_rpm.cpp',[]),
           ('sport-demand',views,'tests/test_factory_sport_demand.cpp',[]),
           ('characterization',['-DSUPRA_V22']+fast,'tests/test_factory_telemetry_patterns.cpp',[]),
           ('notifications',['-DSUPRA_V22']+fast+research,'tests/test_factory_notifications.cpp',['src/hud_core.cpp']),
           ('sport-readings',[],'tests/test_factory_sport_readings.cpp',[]),
           ('worker-outcome',[],'tests/test_worker_outcome.cpp',['src/hud_core.cpp','src/tach_bitmap.cpp']),
           ('diagnostics',['-DSUPRA_FACTORY_DIAGNOSTICS'],'tests/test_factory_diagnostics.cpp',[])]
    try:
        step('compiler',['c++','--version'])
        for name,flags,source,extra in tests:
            exe=a.output/name;step(name+'-build',base+flags+[source]+extra+['-o',exe]);step(name+'-run',[exe])
        common=['src/hud_core.cpp','src/tach_bitmap.cpp','src/standalone_wire.cpp','src/navigation_guard.cpp']
        flags=views+fast+['-DSUPRA_TEST','-DSUPRA_FACTORY_RPM','-DSUPRA_FACTORY_DIAGNOSTICS']
        for name,extra in [('worker-poll',[]),('worker-notifications',['-DSUPRA_FACTORY_NOTIFICATION_RESEARCH'])]:
            step(name+'-build',base+flags+extra+common+['src/factory_rpm.cpp','tests/factory_rpm_timing_boundary.cpp','tools/supra_standalone.cpp','-lpcap','-o',a.output/name])
        step('resident-build',base+views+['-DSUPRA_TEST','-DSUPRA_V2_RESIDENT']+common+['src/factory_lease.cpp','src/factory_stream.cpp','tools/supra_resident.cpp','-lpcap','-o',a.output/'resident'])
        step('workers',[sys.executable,'tests/factory_notification_worker.py','--worker',a.output/'worker-notifications','--poll-worker',a.output/'worker-poll','--profile',a.profile,'--out',a.output/'workers'])
        step('notification-handoff',[sys.executable,'tests/rpm_fast_handoff.py',a.output/'worker-notifications',a.profile,a.output/'notification-handoff'])
        step('polling-recovery',[sys.executable,'tests/rpm_resident_recovery.py','--resident',a.output/'resident','--worker',a.output/'worker-poll','--profile',a.profile,'--out',a.output/'polling-recovery','--cases','lost-reply','blocked-send','stop-during-retry','uncertain-cleanup'])
        step('sport-recovery',[sys.executable,'tests/diagnostic_resident_recovery.py','--sport','--resident',a.output/'resident','--worker',a.output/'worker-poll','--profile',a.profile,'--out',a.output/'sport-recovery','--cases','lost-reply','unselected','factory-during-retry','stop-during-retry','uncertain-cleanup','persistent-loss'])
        step('diagnostic-regression',[sys.executable,'tests/diagnostic_resident_recovery.py','--resident',a.output/'resident','--worker',a.output/'worker-poll','--profile',a.profile,'--out',a.output/'diagnostic-regression','--cases','lost-reply','late-reply'])
    finally:
        assert sha(a.profile)==original
        (a.output/'inputs.json').write_text(json.dumps({'profile_sha256':original,'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'source_sha256':{str(f.relative_to(ROOT)):sha(f) for folder in ('src','tests','tools') for f in (ROOT/folder).glob('*') if f.is_file() and f.suffix in ('.hpp','.cpp','.inc','.py')}},indent=2)+'\n')
        manifest={str(f.relative_to(a.output)):sha(f) for f in a.output.rglob('*') if f.is_file()}
        (a.output/'sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
        assert all(sha(a.output/f)==h for f,h in manifest.items())
if __name__=='__main__':main()
