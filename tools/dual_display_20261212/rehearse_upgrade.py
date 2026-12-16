#!/usr/bin/env python3
"""Exact binary/menu transaction on host files; stop, health and mounts modeled."""
import argparse,hashlib,json,shutil,sys,tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[2];sys.path[:0]=[str(repo/'tools'),str(repo/'tests')]
from dual_display_20261212.upgrade import Upgrade,MenuUpgrade,load,ROOT,STATE,DEST,NAMES,FILES,TOKENS,MARK,HELPER
from rehearse_horizontal_package import Disk
p=argparse.ArgumentParser(description=__doc__)
for n in ('kit','baseline-kit','output'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--bounded-trial',action='store_true')
a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);kit=a.kit.resolve();m=load(kit/'hud-upgrade')
def pair(b):
 u=Upgrade(b,kit/'hud-upgrade');menu=MenuUpgrade(b,kit/'menu-upgrade',u);menu.runtime=lambda:None
 return u,menu
base=out/'private-baseline';b=Disk(base)
for n,path in m['paths'].items():b.p(path).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.baseline_kit/'hud-upgrade/v1'/n,b.p(path))
b.p(STATE).mkdir(parents=True);b.p(ROOT+'/enabled').write_bytes(TOKENS['enabled'])
preferences={'dashboard-mode':b'on\n','shift-mode':b'flash\n','shift-rpm':b'6700\n','shift-light-enabled':b'on\n','dashboard-style':b'6\n','tach-color':b'5\n','display-profile-v21':b'SUPRA-DISPLAY-21\ncolor=12\nslots=0,5,6,7,4\nwarnings=4,7,6\n','minimal-display':None}
for n,data in preferences.items():
 if data is not None:b.p(ROOT+'/'+n).write_bytes(data)
b.p(STATE+'/acceptance.json').write_text(json.dumps(dict(worker_running=True,quarantined=False,available=True,worker_starts=1,uptime_ms=1000)))
b.p(STATE+'/heartbeat').write_text('1010');b.p(STATE+'/active.jsonl').write_text('{"sample_ms":1000}\n')
b.p(DEST).mkdir(parents=True)
for n in FILES:shutil.copyfile(kit/'menu-upgrade/rollback'/n,b.p(DEST+'/'+n))
protected=[ROOT+'/enabled']+[v for n,v in m['paths'].items() if n not in NAMES]+[ROOT+'/'+n for n,v in preferences.items() if v is not None]
b.protect(protected);u,menu=pair(b);u.stage_files();menu.stage_files();u.freeze()
def activate(u,c):return u.activate_trial(c) if a.bounded_trial else u.activate(c)
def forward(u,c):u.switch('v2');c.activate();activate(u,c)
def backward(u,c):c.rollback();u.restore(c)
cases=[]
for branch in ('forward','rollback'):
 source=base
 if branch=='rollback':
  source=out/'private-rollback';shutil.copytree(base,source);b=Disk(source);b.protect(protected);u,c=pair(b);forward(u,c);u.freeze()
  if a.bounded_trial:
   import os
   os.link(b.p(ROOT+'/dual-trial-request'),b.p(ROOT+'/dual-trial-consumed'))
   completion=b.p(ROOT+'/dual-trial-evidence/result.json');completion.parent.mkdir()
   completion.write_text(json.dumps(dict(schema=1,limit_seconds=120,grace_ms=8000,owned_session=True,process_group_gone=True,native_cleanup_recorded=True,evidence_complete=True,request_consumed=True,forced_exit=False,wait_status=0,permanent_enable_modified=False)))
  # A real owner may choose the appended layout and change preferences before
  # rollback. Preserve those later choices except unsupported layout 9.
  b.protected.clear();b.p(ROOT+'/dashboard-style').write_bytes(b'9\n')
  b.p(ROOT+'/shift-rpm').write_bytes(b'6500\n')
  b.p(ROOT+'/cluster-display').write_bytes(b'SUPRA-CLUSTER-1\nmode=1\nlayout=1\nslots=0,1,2,3\n')
 branch_protected=[x for x in protected if not (branch=='rollback' and x==ROOT+'/dashboard-style')]
 if branch=='rollback':branch_protected.append(ROOT+'/cluster-display')
 action=forward if branch=='forward' else backward
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  tree=Path(tmp)/'live';shutil.copytree(source,tree);b=Disk(tree);b.protect(branch_protected);u,c=pair(b);action(u,c);count=b.writes
 for when in ('before','after'):
  for cut in range(1,count+1):
   with tempfile.TemporaryDirectory(dir=out) as tmp:
    tree=Path(tmp)/'live';shutil.copytree(source,tree);b=Disk(tree);b.protect(branch_protected);u,c=pair(b);b.when=when;b.cut=cut
    try:action(u,c)
    except OSError as exc:failure=str(exc)
    else:raise AssertionError('Expected interruption')
    assert b.read(ROOT+'/enabled')==TOKENS['enabled']
    # Either still inhibited or already at the complete exact version.
    if not b.exists(ROOT+'/disabled'):
     u.verify('v2' if branch=='forward' else 'v1')
     if branch=='forward':c.verify()
     else:c.original(DEST)
    b.cut=None
    if b.exists(ROOT+'/disabled'):action(u,c)
    elif branch=='forward':activate(u,c)
    u.verify('v2' if branch=='forward' else 'v1');b.check_protected()
    assert not b.exists(ROOT+'/disabled') and not b.exists(ROOT+'/armed')
    assert b.exists(ROOT+'/'+HELPER)==(branch=='forward')
    if a.bounded_trial:
     assert b.exists(ROOT+'/dual-trial-request')==(branch=='forward')
     if branch=='rollback':assert not b.exists(ROOT+'/dual-trial-consumed')
    if branch=='rollback':assert b.read(ROOT+'/dashboard-style')==b'6\n' and b.read(ROOT+'/shift-rpm')==b'6500\n'
    cases.append(dict(direction=branch,when=when,cut=cut,failure=failure,retry_passed=True))
 (out/'progress.json').write_text(json.dumps(cases,indent=2)+'\n')
# Unknown helper, partial helper and uncertain cleanup must stop before mutation.
refusals=[]
for mode in ('foreign-helper','partial-helper','missing-menu','uncertain-stop','changed-settings'):
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  tree=Path(tmp)/'live';shutil.copytree(base,tree);b=Disk(tree);u,c=pair(b)
  if mode=='foreign-helper':b.p(ROOT+'/'+HELPER).write_bytes(b'foreign')
  elif mode=='partial-helper':b.p(ROOT+'/'+HELPER+'.dual-new').write_bytes(b'foreign')
  elif mode=='uncertain-stop':
   forward(u,c);u.freeze();c.rollback();b.p(ROOT+'/last-resident.status').write_bytes(b'UNCERTAIN\n')
  elif mode in ('missing-menu','changed-settings'):
   u.switch('v2');c.activate()
   if mode=='changed-settings':b.p(ROOT+'/shift-rpm').write_bytes(b'6400\n')
  before=b.writes
  try:
   if mode=='uncertain-stop':u.restore(c)
   elif mode in ('missing-menu','changed-settings'):activate(u,None if mode=='missing-menu' else c)
   else:u.switch('v2')
  except ValueError as exc:refusals.append(dict(case=mode,error=str(exc)))
  else:raise AssertionError('Expected refusal: '+mode)
  assert b.writes==before and b.read(ROOT+'/enabled')==TOKENS['enabled'],(mode,b.writes,before)
if a.bounded_trial:
 for mode in ('unknown-request','unknown-consumed','unknown-partial','consumed-repeat','permanent-with-request','unknown-rollback','missing-trial-result','forced-trial-result','incomplete-trial-result','stale-evidence'):
  with tempfile.TemporaryDirectory(dir=out) as tmp:
   from dual_display_20261212.upgrade import TRIAL_TOKEN
   tree=Path(tmp)/'live';shutil.copytree(base,tree);b=Disk(tree);u,c=pair(b);u.switch('v2');c.activate()
   result_case=mode.endswith('trial-result')
   if mode=='stale-evidence':b.p(ROOT+'/dual-trial-evidence').mkdir()
   name='dual-trial-request.new' if mode=='unknown-partial' else 'dual-trial-consumed' if mode in ('unknown-consumed','consumed-repeat') or result_case else 'dual-trial-request'
   b.p(ROOT+'/'+name).write_bytes(TRIAL_TOKEN if mode in ('consumed-repeat','permanent-with-request') or result_case else b'foreign')
   if result_case and mode!='missing-trial-result':
    completion=b.p(ROOT+'/dual-trial-evidence/result.json');completion.parent.mkdir()
    completion.write_text(json.dumps(dict(schema=1,limit_seconds=120,grace_ms=8000,owned_session=True,process_group_gone=True,native_cleanup_recorded=False,evidence_complete=mode!='incomplete-trial-result',request_consumed=True,forced_exit=mode=='forced-trial-result',wait_status=9,permanent_enable_modified=False)))
   before=b.writes
   try:
    if mode=='stale-evidence':
     b.p(ROOT+'/'+name).unlink();u.activate_trial(c)
    elif mode=='permanent-with-request':u.activate(c)
    elif mode=='unknown-rollback' or result_case:c.rollback()
    else:u.activate_trial(c)
   except ValueError as exc:refusals.append(dict(case=mode,error=str(exc)))
   else:raise AssertionError('Expected refusal: '+mode)
   assert b.writes==before and b.read(ROOT+'/enabled')==TOKENS['enabled']
report=dict(passed=True,scope=__doc__,bounded_normal_boot_trial=a.bounded_trial,interruption_cases=cases,refusals=refusals,settings_preserved=True,permanent_enable_untouched=True,installed_target_unchanged=True,manifest_sha256=hashlib.sha256((kit/'hud-upgrade/manifest.json').read_bytes()).hexdigest())
(out/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=True,interruption_cases=len(cases),refusals=len(refusals))))
