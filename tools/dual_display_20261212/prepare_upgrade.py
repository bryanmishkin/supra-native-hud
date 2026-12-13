#!/usr/bin/env python3
"""Prepare exact application/menu upgrade and rollback, without target access."""
import argparse,hashlib,json,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dual_display_20261212.upgrade import FORMAT,PAIR,HELPER,HELPER_HASH,MENU,MENU_BASELINE,DEST,NAMES,installed_contract,load,MenuUpgrade
p=argparse.ArgumentParser(description=__doc__)
for n in ('review','horizontal','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);h,paths=installed_contract()
def copy(src,dst,h=None):
 b=src.read_bytes();assert not src.is_symlink()
 if h:assert hashlib.sha256(b).hexdigest()==h
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert dst.read_bytes()==b
for v,side,hashes in [('v1','rollback/2.2.0/runtime',{n:h[n] for n in NAMES}),('v2','candidate/runtime',dict(PAIR,**{HELPER:HELPER_HASH}))]:
 for n,d in hashes.items():copy(a.review/side/n,out/'hud-upgrade'/v/n,d)
for folder,side,hashes in [('', 'candidate/menu',MENU),('rollback','rollback/2.2.0/menu',MENU_BASELINE)]:
 for n,d in hashes.items():copy(a.review/side/n,out/'menu-upgrade'/folder/n,d)
for n in ('sync-tool.json','support/sync-qnx'):copy(a.horizontal/'hud-upgrade'/n,out/'hud-upgrade'/n)
manifest=dict(format=FORMAT,baseline_version='2.4.6-rpm-display',candidate_version='dual-display-qualification',public_baseline='2.2.0',public_candidate='unreleased-dual-candidate',v1=h,paths=paths,v2=PAIR,
 helper=dict(name=HELPER,sha256=HELPER_HASH,baseline='absent'),installation_ready=False,qualification='offline transaction preparation; closed receiver qualification and target admission review still required',settings_preserved=True,permanent_startup_preserved=True)
(out/'hud-upgrade/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'menu-upgrade/menu-install.json').write_text(json.dumps(dict(format='supra-dual-menu-upgrade-1',destination=DEST,baseline=MENU_BASELINE,sha256=MENU,instrumented=False),indent=2)+'\n')
load(out/'hud-upgrade');MenuUpgrade.__new__(MenuUpgrade).load(out/'menu-upgrade')
print(json.dumps(dict(path=str(out),installation_ready=False,exact_component_hashes_verified=True)))
