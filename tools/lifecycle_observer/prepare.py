#!/usr/bin/env python3
"""Create an offline observation kit. No SSH, deployment or startup actions."""
import argparse,hashlib,json,shutil,subprocess,sys,uuid,zipfile
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(REPO/'tools'))
from recovery_records_upgrade_contract import installed_contract
from minimal_upgrade_settings import NAMES
from organized_menu_upgrade import CANDIDATE,DEST

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare(a):
    if a.out.exists():raise ValueError('Refusing existing output')
    audit=json.loads(a.audit.read_text());tests=json.loads(a.tests.read_text());dynamic=json.loads(a.dynamic.read_text())
    assert audit['static_gate_passed'] and sha(a.binary)==audit['candidate']['sha256']
    assert tests['all_passed'] and len(tests['cases'])>=14 and all(x['passed'] for x in tests['cases'])
    assert dynamic['all_present'] and dynamic['native_callback_cases']['passed']
    a.out.mkdir(parents=True);nonce=uuid.uuid4().hex;binary='/tmp/supra-lifecycle-'+nonce+'/lifecycle-observer-qnx'
    hashes,paths=installed_contract();preserve={paths[n]:hashes[n] for n in ('supra-resident-qnx','supra-standalone-parked-qnx')}
    preserve.update({DEST+'/'+n:h for n,h in CANDIDATE.items()})
    plan={'schema':1,'kit_id':nonce,'purpose':'Read-only lifecycle-information observation; no HUD upgrade','binary_path':binary,'persistent_output_parent':'/var/opt/supra-hud/lifecycle-observer','canonical_root_required':True,'limits':{'max_seconds':1800,'capture_seconds':900,'qualification_seconds':30,'combined_output_budget':524288,'free_space_reserve':8388608,'first_valid_notification_deadline_seconds':20,'child_alarm_after_window_seconds':5,'guardian_alarm_after_window_seconds':10},'read_only_preservation_hashes':preserve,'byte_compare_before_after':['/var/opt/supra-hud/v1/'+n for n in NAMES]+['/var/opt/supra-hud/v1/enabled','/opt/sys/etc/starter.cfg'],'absence_compare_before_after':['/var/opt/supra-hud/v1/armed','/var/opt/supra-hud/v1/disabled'],'native_library':{'path':'/opt/sys/lib/libsys_dsi_colibry.cpp-ne.so.8','sha256':dynamic['library_sha256']},'self_check_argv':[binary,'--self-check'],'inspect_root_argv':[binary,'--inspect-root','/var/opt/supra-hud/lifecycle-observer'],'runs':[],'target_runtime_qualified':False,'deployed':False,'automatic_restart':False,'startup_changes':False,'installed_hud_changed':False,'warning':'Observer subscription may affect wakefulness; this records logical state, not electrical sleep. Complete HU poweroff kills the observer. A later manual launch is a separate current-state observation.'}
    for name,seconds in [('qualification',30),('natural_shutdown_window',900),('post_wake_if_new_process',30)]:
        run=uuid.uuid4().hex;plan['runs'].append({'purpose':name,'run':run,'launch_argv':[binary,'--launch','{canonical_evidence_root}',run,str(seconds),'524288','8388608'],'stop_argv':[binary,'--stop','{canonical_evidence_root}',run],'idle_argv':[binary,'--check-idle','{canonical_evidence_root}'],'evidence_directory':'{canonical_evidence_root}/'+run,'retrieve':['identity.json','events.jsonl','summary.json'],'optional_retrieve':['stop'],'cleanup_condition':'Retrieve originals, verify local hashes and decoded completion, then verify no active observer. Unknown outcome: retain all files; no retry or cleanup.'})
    (a.out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    for src,name in [(a.binary,'lifecycle-observer-qnx'),(a.audit,'target-audit.json'),(a.tests,'offline-tests.json'),(a.dynamic,'dynamic-binding-audit.json'),(REPO/'tools/lifecycle_observer/decode.py','decode.py'),(REPO/'docs/NEXT-LIFECYCLE-OBSERVER-2026-12-16.md','NEXT-CAR.md'),(REPO/'vendor/nbt/LICENSE.md','NBT-LICENSE.md')]:shutil.copy2(src,a.out/name)
    (a.out/'NOTICE.txt').write_text('Required Notice: Copyright (c) 2026 nanaisu - NBT-AAD (https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)\nReuses the preserved DsiClient implementation under PolyForm Noncommercial 1.0.0; see NBT-LICENSE.md.\n')
    entries=[{'path':p.relative_to(a.out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(a.out.rglob('*')) if p.is_file()]
    manifest={'schema':1,'format':'supra-lifecycle-observer-1','source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'binary_sha256':sha(a.binary),'files':entries,'target_execution':False,'installed_hud_modified':False}
    (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive=a.out.with_suffix('.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(a.out.iterdir()):z.write(p,p.name)
    verify(a.out)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={x['path'] for x in entries}|{'manifest.json'}
        for x in entries:assert hashlib.sha256(z.read(x['path'])).hexdigest()==x['sha256']
    print(json.dumps({'kit':str(a.out),'archive':str(archive),'sha256':sha(archive),'files':len(entries),'target_runtime_qualified':False}))

def verify(root):
    m=json.loads((root/'manifest.json').read_text());assert m['format']=='supra-lifecycle-observer-1'
    assert {p.name for p in root.iterdir()}=={x['path'] for x in m['files']}|{'manifest.json'}
    for x in m['files']:
        p=root/x['path'];assert not p.is_symlink() and p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256']
    return m
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',type=Path)
    for n in ('binary','audit','tests','dynamic','out'):p.add_argument('--'+n,type=lambda x:Path(x).resolve())
    a=p.parse_args()
    if a.verify:verify(a.verify);print('Kit hashes verified')
    else:
        if not all(getattr(a,n) for n in ('binary','audit','tests','dynamic','out')):p.error('All preparation inputs required')
        prepare(a)
