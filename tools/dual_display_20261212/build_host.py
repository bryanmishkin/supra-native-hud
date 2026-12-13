#!/usr/bin/env python3
"""Build explicit host-boundary integration artifacts, not target binaries."""
import argparse,hashlib,json,subprocess,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--normal-boot-trial',action='store_true');p.add_argument('--reuse-base',type=Path);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2]
assert bool(a.reuse_base)==a.normal_boot_trial,'Normal-boot guard control reuses exact worker and producer artifacts'
common=['c++','-std=c++98','-O2','-Wall','-Wextra','-Werror','-DSUPRA_DUAL_DISPLAY','-DSUPRA_MINIMAL_HUD','-DSUPRA_TEST','-DSUPRA_V24','-DSUPRA_V23','-DSUPRA_V22','-Isrc']
core=['src/hud_core.cpp','src/tach_bitmap.cpp','src/standalone_wire.cpp','src/navigation_guard.cpp']
commands={
 'worker':common+['-DSUPRA_FACTORY_RPM','-DSUPRA_FACTORY_DIAGNOSTICS','-DSUPRA_FACTORY_RPM_FAST','-DSUPRA_FACTORY_RPM_POLL_MS=10','-Ivendor/nbt/src']+core+['tests/factory_rpm_stub.cpp','tools/supra_standalone.cpp','tests/factory_diagnostics_stub.cpp','-lpcap','-pthread'],
 'producer':['c++','-std=c++11','-O2','-Wall','-Wextra','-Werror','-DSUPRA_DUAL_HOST_TEST','-Isrc','-Itools/dual_display_20261212','-Itools/pip/include','-Ivendor/ryseek-pip','tools/dual_display_20261212/cluster_producer.cpp','tests/dual_screen_boundary.cpp'],
 'resident':common+['-DSUPRA_V2_RESIDENT']+core+['src/factory_lease.cpp','src/factory_stream.cpp','tools/supra_resident.cpp','-lpcap','-pthread']}
results=[]
for name,argv in commands.items():
 if a.reuse_base and name!='resident':
  source=a.reuse_base/name;record=next(x for x in json.loads((a.reuse_base/'results.json').read_text()) if x['name']==name)
  assert hashlib.sha256(source.read_bytes()).hexdigest()==record['sha256']
  shutil.copy2(source,out/name);results.append(dict(name=name,reused_from=str(source.resolve()),exit_code=0,sha256=record['sha256']));continue
 if a.normal_boot_trial:argv+=['-DSUPRA_BOOT_TRIAL_HOST_PATHS']
 argv+=['-o',str(out/name)]
 with (out/(name+'.log')).open('w') as f:r=subprocess.run(argv,cwd=repo,stdout=f,stderr=subprocess.STDOUT)
 results.append(dict(name=name,argv=argv,exit_code=r.returncode,sha256=hashlib.sha256((out/name).read_bytes()).hexdigest() if not r.returncode else None))
 (out/'results.json').write_text(json.dumps(results,indent=2)+'\n');r.check_returncode();print(name,flush=True)
