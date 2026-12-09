#!/usr/bin/env python3
"""Package public2.1.0 from the exact installed worker/menu; offline only.

Explicit public allowlists exclude factory inputs, profiles, SDK utilities,
credentials and recordings. Historical packagers and source tags are preserved.
"""
import argparse,json,subprocess,zipfile,re,posixpath
from pathlib import Path
from package_public_v2 import COMMON,CURRENT,MENU,sha,read
from v2_upgrade import load
from v241_menu_verify import load_package

WORKER='bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488'
TOOLS=('v2_upgrade.py','run_v1_validation.py','verify_current_v1_test_baseline.py',
       'verify_installed_v2_baseline.py','verify_installed_v21_baseline.py',
       'verify_installed_v22_baseline.py','verify_installed_v23_baseline.py',
       'verify_installed_v231_baseline.py','verify_installed_v24_baseline.py',
       'v22_menu_install.py','v23_menu_upgrade.py','v24_menu_upgrade.py','v241_menu_verify.py','verify_installed_v241_baseline.py','ramp_upgrade_settings.py','ramp_menu_upgrade.py',
       'prepare_v2_upgrade.py','prepare_release21_upgrade.py','prepare_v241_upgrade.py',
       'audit_target.py','audit_v2_settings.py')
DOCS=('V1-BASELINE.json','V1-CURRENT-RECOVERY.json','PERSISTENT-UPGRADES-2026-12-08.md',
      'V2-INSTALL-KIT-README.md','NEXT-FACTORY-METRICS-UPGRADE.md','INSTALL-2.1.md','UPGRADE-2.1.md',
      'RELEASE-2.1.md')

def documentation(repo,path):
    text=read(path).decode('utf-8')
    base=path.relative_to(repo).parent.as_posix()
    def link(match):
        target=match.group(1)
        if target.startswith(('#','https://','http://','mailto:')):return match.group(0)
        if ' ' in target:return match.group(0)
        resolved=posixpath.normpath(posixpath.join(base,target))
        return '](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/'+resolved+')'
    return re.sub(r'\]\(([^)]+)\)',link,text).encode('utf-8')

def write_archive(out,name,payload,executables,metadata):
    manifest=dict(metadata,sha256={n:sha(b) for n,b in sorted(payload.items())})
    payload=dict(payload)
    payload['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    payload['SHA256SUMS']=''.join(sha(b)+'  '+n+'\n' for n,b in sorted(payload.items())).encode()
    archive=out/(name+'.zip')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n,b in sorted(payload.items()):
            i=zipfile.ZipInfo(name+'/'+n,(2026,12,9,0,0,0));i.create_system=3
            i.external_attr=(0o100755 if n in executables else 0o100644)<<16
            i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None or len(z.namelist())!=len(payload):raise ValueError('ZIP integrity failed')
        for n,b in payload.items():
            if z.read(name+'/'+n)!=b:raise ValueError('ZIP readback differs: '+n)
    return dict(archive=archive.name,sha256=sha(read(archive)),bytes=archive.stat().st_size,
                files=len(payload),archive_readback_verified=True)

def package(repo,kit,source_hashes,out):
    if out.exists():raise ValueError('Refuse to overwrite release output')
    hud=load(kit);menu=load_package(kit/'unchanged-menu')
    accepted=json.loads(read(repo/'docs/evidence/factory-metrics-installed-20261209.json'))
    selected=json.loads(read(repo/'docs/NEXT-DEPLOYMENT.json'))
    cold=json.loads(read(repo/'docs/evidence/factory-metrics-cold-start-20261209.json'))
    if hud['format']!='supra-v241-upgrade-1' or hud['v2']['supra-standalone-parked-qnx']!=WORKER:
        raise ValueError('Not the installed2.1.0 correction')
    if not (accepted.get('owner_normal_restart_confirmed') is True and
            accepted.get('owner_boost_and_gear_visible') is True and
            accepted.get('post_restart',{}).get('health',{}).get('machine_health_verified') is True and
            accepted.get('post_restart',{}).get('settings_unchanged') is True and
            accepted.get('post_restart',{}).get('permanent_startup_preserved') is True and
            accepted.get('session_closed_utc')):
        raise ValueError('Missing installed-worker acceptance')
    if cold.get('owner_cold_start_without_enet_confirmed') is not True or cold.get('worker_sha256')!=WORKER:
        raise ValueError('Missing matching cold-start report')
    if accepted['installed_worker_sha256']!=WORKER or selected['version']!='2.4.1' or selected['public_version']!='2.1.0':
        raise ValueError('Accepted/selected version differs')
    for n in ('manifest.json','unchanged-menu/menu-install.json'):
        if sha(read(kit/n))!=selected['kit_identity'][n]:raise ValueError('Changed private source package: '+n)
    inputs=json.loads(read(source_hashes))
    required={p.relative_to(repo).as_posix() for p in (repo/'src').rglob('*') if p.is_file()}|{'tools/supra_standalone.cpp'}
    if set(inputs)!=required:raise ValueError('Incomplete worker source provenance')
    for n,h in inputs.items():
        p=Path(n)
        if p.is_absolute() or '..' in p.parts or sha(read(repo/p))!=h:raise ValueError('Production source differs: '+n)
    payload={};executable=set()
    def add(n,p,h=None,execute=False):
        b=documentation(repo,p) if n in ('README.md','INSTALL.md','UPGRADE.md') else read(p)
        if h is not None and sha(b)!=h:raise ValueError('Artifact identity differs: '+n)
        payload[n]=b
        if execute:executable.add(n)
    for n in COMMON:add('runtime/'+n,kit/'v1'/n,hud['v1'][n],True)
    for n in CURRENT:add('runtime/'+n,kit/'v2'/n,hud['v2'][n],True)
    for n in MENU:add('menu/SupraV22Settings/'+n,kit/'unchanged-menu'/n,menu['sha256'][n],n.endswith('.so'))
    for n,p in [('README.md',repo/'docs/RELEASE-2.1.md'),('INSTALL.md',repo/'docs/INSTALL-2.1.md'),
                ('UPGRADE.md',repo/'docs/UPGRADE-2.1.md'),('THIRD_PARTY_NOTICES.md',repo/'THIRD_PARTY_NOTICES.md'),
                ('vendor/nbt/LICENSE.md',repo/'vendor/nbt/LICENSE.md'),('production-source-sha256.json',source_hashes)]:add(n,p)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    metadata=dict(format='supra-public-runtime-2',release_version='2.1.0',internal_version='2.4.1',
                  tag='v2.1.0',source_commit=commit,geometry=[230,36],binary_rebuild=False,
                  internal_names_preserved=True,production_source_inputs_verified=len(inputs),
                  target='Reference 2026 GR Supra 3.0 Premium 6MT; NBTevo_T24081I; QNX 6.5 ARM32 LE',
                  scope='Exact cold-start-confirmed worker and installed production menu; private target-specific installation inputs required', owner_cold_start_confirmed=True, road_endurance_verified=False)
    upgrade={'tools/'+n:read(repo/'tools'/n) for n in TOOLS}
    upgrade.update({'docs/'+n:(documentation(repo,repo/'docs'/n) if n.endswith('.md') else read(repo/'docs'/n)) for n in DOCS})
    upgrade.update({'README.md':b'# Supra HUD 2.1.0 Upgrade Tools\n\nSee [the upgrade guide](docs/UPGRADE-2.1.md) for offline preparation and the exact worker/menu transaction. Python 3 is required; preparation additionally uses pyelftools. These tools require exact private baseline, runtime and rollback inputs. They do not grant vehicle access and default to an offline plan.\n',
                    'THIRD_PARTY_NOTICES.md':read(repo/'THIRD_PARTY_NOTICES.md'),
                    'vendor/nbt/LICENSE.md':read(repo/'vendor/nbt/LICENSE.md')})
    out.mkdir(parents=True)
    results=[write_archive(out,'Supra-HUD-2.1.0-Runtime',payload,executable,metadata),
             write_archive(out,'Supra-HUD-2.1.0-Upgrade-Tools',upgrade,set(),dict(metadata,format='supra-public-upgrade-tools-1',scope='Offline-by-default reference-target preparation/controllers; no private kit, factory binaries, profile or SDK utility'))]
    (out/'SHA256SUMS.txt').write_text(''.join(r['sha256']+'  '+r['archive']+'\n' for r in results))
    report=dict(release_version='2.1.0',internal_version='2.4.1',source_commit=commit,
                archives=results,worker_sha256=WORKER,application_components=len(COMMON)+len(CURRENT),
                production_menu_files=len(MENU),production_source_inputs_verified=len(inputs),
                private_inputs_included=False,binary_rebuild=False)
    (out/'verification.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('kit','source-hashes','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(package(Path(__file__).resolve().parents[1],a.kit,a.source_hashes,a.output),indent=2))
