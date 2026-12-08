#!/usr/bin/env python3
"""Offline V2.2.2 two-binary package; exact installed V2.2 rollback; menus unchanged."""
import argparse,json,shutil
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v22_baseline import contract
from audit_target import audit
def prepare(baseline,resident,worker,runtime,out,version="2.2.2"):
 if version not in ("2.2.2","2.3"):raise ValueError("Unexpected candidate version")
 hashes,paths=contract()
 sync=baseline/'support/sync-qnx'
 if not sync.is_file() or sha(sync)!='d433e6bf971e62d2e35e8c95a3177a6e53adf6434f3658dbac8abf3fa34fbfe9':raise ValueError('Use the corrected installed-V2.2 kit with its pinned sync helper')
 for n in ('sync-tool.json','sync-audit.json'):
  if not (baseline/n).is_file():raise ValueError('Missing sync helper provenance: '+n)
 sources={n:baseline/('v2' if n in NAMES else 'v1')/n for n in hashes}
 for n,p in sources.items():
  if sha(p)!=hashes[n]:raise ValueError('Wrong installed V2.2 rollback: '+n)
 audits={n:audit(p,runtime) for n,p in zip(NAMES,(resident,worker))}
 if not all(a['static_gate_passed'] for a in audits.values()):raise ValueError('Target audit failed')
 out.mkdir(parents=True,exist_ok=False)
 (out/'v1').mkdir();(out/'v2').mkdir()
 # Historical slot names are retained for the tested transaction controller.
 # The manifest and README identify v1=installed V2.2 and v2=candidate V2.2.2.
 for n,p in sources.items():shutil.copyfile(p,out/'v1'/n)
 for n,p in zip(NAMES,(resident,worker)):shutil.copyfile(p,out/'v2'/n)
 m={'format':'supra-v23-upgrade-1' if version=='2.3' else 'supra-v222-upgrade-1','baseline_version':'2.2','candidate_version':version,'v1':hashes,'v2':{n:sha(out/'v2'/n) for n in NAMES},'paths':paths,'firmware_modified':False,'gear_mapping_verified':True,'gear_scope':'Reference car DME12 DID5940: 0c,c0,81,82,84,88,90,a0; other states unavailable','trip_retention':'16 resident sessions; 2x256KiB each; 8MiB free reserve; bounded/incomplete across overwrite or power loss','native_settings_plugin_included':False,'preferences':{'dashboard':'on/off; default on','shift_light':'on/off; default on','shift_mode':'steady/flash; default steady','shift_rpm':'1000..7000 step100; default6500'}}
 if version=='2.3':m['preferences'].update(dashboard_style='1=Wave,2=Converge,3=Orbit; default1',tach_color='0=Cyan,1=White,2=Blue,3=Green,4=Amber,5=Violet; default0')
 (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(out/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json'):
  p=baseline/n
  if p.is_dir():shutil.copytree(p,out/n)
  else:shutil.copyfile(p,out/n)
 package_controller(out)
 root=Path(__file__).resolve().parents[1]
 shutil.copyfile(root/('docs/V2-3-INSTALL-KIT-README.md' if version=='2.3' else 'docs/V2-2-2-INSTALL-KIT-README.md'),out/'README.md')
 shutil.copyfile(root/'docs/V2-2-2-QUALITY-2026-12-07.md',out/'V2-2-2-QUALITY-2026-12-07.md')
 if version=='2.3':shutil.copyfile(root/'docs/V2-3-LAYOUTS-2026-12-08.md',out/'V2-3-LAYOUTS-2026-12-08.md')
 shutil.copyfile(root/'tools/summarize_boost_diagnostics.py',out/'tools/summarize_boost_diagnostics.py')
 shutil.copyfile(root/'tools/summarize_trip_logs.py',out/'tools/summarize_trip_logs.py')
 (out/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
 return m
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('baseline','resident','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.baseline,a.resident,a.worker,a.runtime,a.output),indent=2))
