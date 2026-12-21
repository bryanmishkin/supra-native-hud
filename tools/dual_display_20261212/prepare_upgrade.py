#!/usr/bin/env python3
"""Prepare exact application/menu upgrade and rollback, without target access."""
import argparse,hashlib,json,shutil,sys,subprocess,tempfile,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dual_display_20261212.upgrade import FORMAT,PAIR,HELPER,HELPER_HASH,MENU,MENU_BASELINE,DEST,NAMES,installed_contract,load,MenuUpgrade
from prepare_v2_upgrade import package_controller
from dual_display_20261212.trial_qualification import validate_receipt
p=argparse.ArgumentParser(description=__doc__)
for n in ('review','horizontal','output'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--stationary-qualification',type=Path,help='Exact closed offline receiver qualification; enables only the bounded stationary-trial phases')
a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);h,paths=installed_contract()
def copy(src,dst,h=None):
 b=src.read_bytes();assert not src.is_symlink()
 if h:assert hashlib.sha256(b).hexdigest()==h
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert dst.read_bytes()==b
for v,side,hashes in [('v1','rollback/current/runtime',{n:h[n] for n in NAMES}),('v2','candidate/runtime',dict(PAIR,**{HELPER:HELPER_HASH}))]:
 for n,d in hashes.items():copy(a.review/side/n,out/'hud-upgrade'/v/n,d)
for folder,side,hashes in [('', 'candidate/menu',MENU),('rollback','rollback/current/menu',MENU_BASELINE)]:
 for n,d in hashes.items():copy(a.review/side/n,out/'menu-upgrade'/folder/n,d)
for n in ('sync-tool.json','support/sync-qnx'):copy(a.horizontal/'hud-upgrade'/n,out/'hud-upgrade'/n)
manifest=dict(format=FORMAT,baseline_version='2.4.6-frame-stability',candidate_version='dual-recovery-20261216',public_baseline='installed-frame-stability',public_candidate='unreleased-dual-candidate',v1=h,paths=paths,v2=PAIR,stationary_trial_ready=False,
 helper=dict(name=HELPER,sha256=HELPER_HASH,baseline='absent'),installation_ready=False,qualification='offline transaction preparation; closed receiver qualification and target admission review still required',settings_preserved=True,permanent_startup_preserved=True,normal_boot_trial=dict(seconds=120,grace_ms=8000,one_shot=True,automatic_restore=False,startup_files_changed=False))
# Include the already-built inventory used by the handoff. It is a separate
# qualification tool, never an installed/runtime component or automatic step.
inventory='qualification/screen-inventory-qnx'
inventory_hash='c222d1b204aecbe41ee1ef7c83b0ead10d167844f39568c1cfeb18b8ba4e1d30'
copy(a.review/inventory,out/inventory,inventory_hash)
manifest['qualification_tools']={inventory:dict(sha256=inventory_hash,scope='Own-context Screen inventory; no window creation or posting',automatic_execution=False,installed=False)}
for name in ('target-audit.json','normal-boot-resident-audit.json','native-screen.json','native-menu.json'):
 copy(a.review/'evidence'/name,out/'evidence'/name)
if a.stationary_qualification:
 validate_receipt(json.loads(a.stationary_qualification.read_text()),manifest,MENU)
 copy(a.stationary_qualification,out/'hud-upgrade/stationary-qualification.json')
 manifest.update(stationary_trial_ready=True,stationary_qualification_sha256=hashlib.sha256(a.stationary_qualification.read_bytes()).hexdigest(),qualification='offline stationary trial only; physical routing and permanent acceptance remain required')
(out/'hud-upgrade/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'menu-upgrade/menu-install.json').write_text(json.dumps(dict(format='supra-dual-menu-upgrade-1',destination=DEST,baseline=MENU_BASELINE,sha256=MENU,instrumented=False),indent=2)+'\n')
load(out/'hud-upgrade');MenuUpgrade.__new__(MenuUpgrade).load(out/'menu-upgrade')
repo=Path(__file__).resolve().parents[2];hud=out/'hud-upgrade'
package_controller(hud)
copy(Path(__file__).with_name('upgrade.py'),hud/'tools/dual_display_20261212/upgrade.py')
copy(Path(__file__).with_name('trial_qualification.py'),hud/'tools/dual_display_20261212/trial_qualification.py')
for dest in (out/'README.md',hud/'README.md'):
 text=(repo/'docs/DUAL-QUALIFICATION-2026-12-21.md').read_text()
 if not a.stationary_qualification:
  text='**This package copy is review-only: no qualifying receipt was supplied. Its manifest remains disabled.**\n\n'+text
 dest.write_text(text)
for folder in (out,hud):
 copy(repo/'docs/DUAL-RECOVERY-TRIAL-2026-12-16.md',folder/'DUAL-RECOVERY-TRIAL-2026-12-16.md')
 copy(repo/'docs/DUAL-STARTUP-2026-12-19.md',folder/'DUAL-STARTUP-2026-12-19.md')
 copy(repo/'docs/evidence/dual-startup-20261219.json',folder/'evidence/dual-startup-20261219.json')
 copy(repo/'docs/evidence/dual-qualification-20261221.json',folder/'evidence/dual-qualification-20261221.json')
 for image in ('independent-cluster.png','independent-hud.png'):
  copy(repo/'docs/images/dual-qualification-20261221'/image,folder/'images/dual-qualification-20261221'/image)
proof=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),installation_ready=False,offline_phases=[])
with tempfile.TemporaryDirectory() as cwd:
 for phase in ('preflight','collect','collect-trial','stage','freeze','switch','menu-stage','menu-activate','menu-rollback','activate','activate-trial','rollback','verify-candidate'):
  r=subprocess.run([sys.executable,'-I',str(hud/'tools/dual_display_20261212/upgrade.py'),phase,'--kit',str(out)],cwd=cwd,text=True,capture_output=True)
  assert r.returncode==0,(phase,r.stderr);answer=json.loads(r.stdout);assert answer['offline'] and not answer['installation_ready'];proof['offline_phases'].append(answer)
(out/'package-validation.json').write_text(json.dumps(proof,indent=2)+'\n')
for folder in (hud,out/'menu-upgrade',out):
 (folder/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(folder))+'\n' for f in sorted(folder.rglob('*')) if f.is_file() and f.name!='SHA256SUMS' and '__pycache__' not in f.parts))
archive=out.with_suffix('.zip');assert not archive.exists()
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file() and '__pycache__' not in f.parts:z.write(f,out.name+'/'+str(f.relative_to(out)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for f in out.rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts:assert z.read(out.name+'/'+str(f.relative_to(out)))==f.read_bytes()
print(json.dumps(dict(path=str(out),installation_ready=False,exact_component_hashes_verified=True,offline_phases=len(proof['offline_phases']),archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),archive_readback_verified=True)))
