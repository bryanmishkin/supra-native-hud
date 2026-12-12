#!/usr/bin/env python3
"""Build explicit host-boundary integration artifacts, not target binaries."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2]
common=['c++','-std=c++98','-O2','-Wall','-Wextra','-Werror','-DSUPRA_DUAL_DISPLAY','-DSUPRA_MINIMAL_HUD','-DSUPRA_TEST','-DSUPRA_V24','-DSUPRA_V23','-DSUPRA_V22','-Isrc']
core=['src/hud_core.cpp','src/tach_bitmap.cpp','src/standalone_wire.cpp','src/navigation_guard.cpp']
commands={
 'worker':common+['-DSUPRA_FACTORY_RPM','-DSUPRA_FACTORY_DIAGNOSTICS','-DSUPRA_FACTORY_RPM_FAST','-DSUPRA_FACTORY_RPM_POLL_MS=10','-Ivendor/nbt/src']+core+['tests/factory_rpm_stub.cpp','tools/supra_standalone.cpp','tests/factory_diagnostics_stub.cpp','-lpcap','-pthread'],
 'producer':['c++','-std=c++11','-O2','-Wall','-Wextra','-Werror','-DSUPRA_DUAL_HOST_TEST','-Isrc','-Itools/dual_display_20261212','-Itools/pip/include','-Ivendor/ryseek-pip','tools/dual_display_20261212/cluster_producer.cpp','tests/dual_screen_boundary.cpp'],
 'resident':common+['-DSUPRA_V2_RESIDENT']+core+['src/factory_lease.cpp','src/factory_stream.cpp','tools/supra_resident.cpp','-lpcap','-pthread']}
results=[]
for name,argv in commands.items():
 argv+=['-o',str(out/name)]
 with (out/(name+'.log')).open('w') as f:r=subprocess.run(argv,cwd=repo,stdout=f,stderr=subprocess.STDOUT)
 results.append(dict(name=name,argv=argv,exit_code=r.returncode,sha256=hashlib.sha256((out/name).read_bytes()).hexdigest() if not r.returncode else None))
 (out/'results.json').write_text(json.dumps(results,indent=2)+'\n');r.check_returncode();print(name,flush=True)
