#!/usr/bin/env python3
"""Assemble target-compiled development artifacts and exact component rollback.

This is intentionally NOT an installer. Native receiver capture recovery is an
open gate; existing production transaction controllers must not accept this kit.
"""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('evidence','horizontal','output'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--build',default='build-runtime-05')
p.add_argument('--audit',default='regression-target-audit-06.json')
p.add_argument('--boot-resident',type=Path)
p.add_argument('--boot-resident-audit',type=Path)
a=p.parse_args();ev=a.evidence.resolve();old=a.horizontal.resolve();out=a.output.resolve();assert not out.exists() and not out.with_suffix('.zip').exists()
repo=Path(__file__).resolve().parents[2];commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
build=ev/a.build;audit_path=ev/a.audit
assert build.parent==ev and audit_path.parent==ev
audit=json.loads(audit_path.read_text());assert len(audit['artifacts'])==4
for r in audit['artifacts']:assert r['name_comparison_passed'] and sha(build/r['filename'])==r['sha256']
assert bool(a.boot_resident)==bool(a.boot_resident_audit)
if a.boot_resident:
 br=json.loads(a.boot_resident_audit.read_text());assert len(br['artifacts'])==1
 b=br['artifacts'][0];assert b['filename']=='supra-resident-qnx' and b['name_comparison_passed'] and sha(a.boot_resident)==b['sha256']
menu=ev/'menu-native-01/menu';proof=json.loads((ev/'menu-native-01/preparation.json').read_text());assert json.loads((ev/'menu-native-01/result.json').read_text())['passed']
for n,h in proof['production'].items():assert sha(menu/n)==h
assert sha(menu/'libSupraV22Settings.so')==sha(build/'production/libSupraV22Settings.so')
hud=json.loads((old/'hud-upgrade/manifest.json').read_text());m=json.loads((old/'menu-upgrade/menu-install.json').read_text());assert hud['format']=='supra-horizontal-upgrade-1' and hud['baseline_version']=='2.4.6-rpm-display'
assert hud['v1']['supra-resident-qnx']=='6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b'
assert hud['v1']['supra-standalone-parked-qnx']=='ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a'
out.mkdir(mode=0o700)
def copy(f,name,expected=None):
 assert f.is_file() and not f.is_symlink()
 if expected:assert sha(f)==expected,(str(f),'unexpected identity')
 d=out/name;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,d);assert sha(d)==sha(f)
for n in ('supra-resident-qnx','supra-standalone-parked-qnx','supra-cluster-producer-qnx'):copy(a.boot_resident if n=='supra-resident-qnx' and a.boot_resident else build/n,'candidate/runtime/'+n)
if a.boot_resident:copy(a.boot_resident_audit,'evidence/normal-boot-resident-audit.json')
for n,h in proof['production'].items():copy(menu/n,'candidate/menu/'+n,h)
copy(ev/'build-qnx-06/dual-panel-probe-qnx','qualification/dual-panel-probe-qnx')
copy(ev/'build-qnx-05/screen-inventory-qnx','qualification/screen-inventory-qnx')
for version,side,hashes,mdir,mhash in [('2.2.0','v1',hud['v1'],old/'menu-upgrade/rollback',m['baseline']),('2.3.0-candidate','v2',hud['v2'],old/'menu-upgrade',m['sha256'])]:
 for n in ('supra-resident-qnx','supra-standalone-parked-qnx'):copy(old/'hud-upgrade'/side/n,'rollback/'+version+'/runtime/'+n,hashes[n])
 for n,h in mhash.items():copy(mdir/n,'rollback/'+version+'/menu/'+n,h)
copy(audit_path,'evidence/target-audit.json');copy(ev/'screen-native-06/result.json','evidence/native-screen.json');copy(ev/'menu-native-01/result.json','evidence/native-menu.json')
copy(ev/'process-regression-06/result.json','evidence/helper-process-controls.json')
for n in ('DUAL-DISPLAY-REVIEW-2026-12-12.md','DUAL-DISPLAY-2026-12-12.md','DUAL-EMULATOR-QUALIFICATION-2026-12-12.md'):copy(repo/'docs'/n,'docs/'+n)
manifest=dict(format='supra-dual-display-review-1',source_commit=commit,branch='feature/dual-display-20261212',installed=False,released=False,installation_ready=False,
 blockers=['Native receiver supervision and capture restart must remain valid throughout endurance; see the current qualification report and retained failed controls.','Native QNX Screen posting and paired receiver rendering use separate qualified boundaries; complete target video routing remains unmeasured.','Normal-boot bounded-trial transaction must pass its current exact-artifact rehearsal before review.'],
 native_screen_window='268444457; owned context only, original factory windows untouched',
 persistence=dict(cluster_file='/var/opt/supra-hud/v1/cluster-display',format='SUPRA-CLUSTER-1',missing='Mirror HUD',invalid='refuse new drawing',hud_settings='Preserve exact bytes and absences of all existing settings',startup='Preserve permanent enabled bytes; no startup file changes'),
 rollback=dict(order=['Quiesce through existing owned handoff; require CLEAN and child reaped','Restore exact selected baseline menu and read-only protection','Restore exact selected baseline worker and supervisor','Remove experiment helper only after identity and stopped ownership checks','Preserve all settings and permanent enable; map style9 only when returning to2.2 under existing policy','Fresh baseline health and separately authorized normal restart'],scope='Exact components, not an executed dual-display installation transaction. Unchanged hook, firmware, original profile and startup remain in the private baseline recovery. No original firmware/profile/library/SDK payload in this package.'),
 unchanged_baseline_paths={n:dict(sha256=hud['v1'][n],path=hud['paths'][n]) for n in hud['paths'] if n not in ('supra-resident-qnx','supra-standalone-parked-qnx')},
 artifacts=[dict(path=str(f.relative_to(out)),bytes=f.stat().st_size,sha256=sha(f),evidence_classification='target-compiled-not-installed' if f.parts[-2] in ('runtime','qualification') else 'private-review-evidence') for f in sorted(out.rglob('*')) if f.is_file()])
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'README.md').write_text('# Dual-display development review kit\n\nNOT approved for installation. Read docs/DUAL-DISPLAY-REVIEW-2026-12-12.md.\n\nFour ARM QNX components and production menus are included, plus bounded qualification programs and exact 2.2/2.3 component rollback. There is no automatic installer or vehicle connection step. Manifest installation_ready is false. The retained production upgrade controller intentionally rejects this new review format.\n')
# Exercise exact component copy/restore locally, without claiming a target transaction.
for version in ('2.2.0','2.3.0-candidate'):
 for f in (out/'rollback'/version).rglob('*'):
  if f.is_file():assert f.read_bytes()==((old/'hud-upgrade'/('v1' if version=='2.2.0' else 'v2')/f.name) if f.parent.name=='runtime' else ((old/'menu-upgrade/rollback' if version=='2.2.0' else old/'menu-upgrade')/f.name)).read_bytes()
(out/'SHA256SUMS').write_text(''.join(sha(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
with zipfile.ZipFile(out.with_suffix('.zip'),'x',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(out)))
with zipfile.ZipFile(out.with_suffix('.zip')) as z:
 assert z.testzip() is None
 for f in out.rglob('*'):
  if f.is_file():assert z.read(str(f.relative_to(out)))==f.read_bytes()
print(json.dumps(dict(package=str(out),archive_sha256=sha(out.with_suffix('.zip')),installation_ready=False,exact_rollback_components_verified=True,archive_readback=True)))
