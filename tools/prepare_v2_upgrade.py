#!/usr/bin/env python3
"""Offline-only, exact-current-V1 rollback and audited V2 upgrade package."""
import argparse,hashlib,json,shutil
from pathlib import Path
from verify_current_v1_test_baseline import contract,CURRENT_RESIDENT
from audit_target import audit
NAMES=('supra-resident-qnx','supra-standalone-parked-qnx')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare(old,current,resident,worker,runtime,out):
 hashes,paths=contract()
 if sha(current)!=CURRENT_RESIDENT:raise ValueError('Wrong current V1 supervisor')
 for name,digest in hashes.items():
  source=current if name==NAMES[0] else old/({'installed-nav.cfg':'nav-after.cfg','installed-system.cfg':'system-after.cfg'}.get(name,name))
  if sha(source)!=digest:raise ValueError('Wrong rollback bytes: '+name)
 audits={name:audit(p,runtime) for name,p in zip(NAMES,(resident,worker))}
 if not all(x['static_gate_passed'] for x in audits.values()):raise ValueError('Target audit failed')
 out.mkdir(parents=True,exist_ok=False)
 for version in ('v1','v2'):(out/version).mkdir(mode=0o700)
 for name in hashes:
  source=current if name==NAMES[0] else old/({'installed-nav.cfg':'nav-after.cfg','installed-system.cfg':'system-after.cfg'}.get(name,name))
  shutil.copyfile(source,out/'v1'/name)
 for name,p in zip(NAMES,(resident,worker)):shutil.copyfile(p,out/'v2'/name)
 (out/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 manifest={'format':'supra-v2-upgrade-1','v1':hashes,'paths':paths,'v2':{n:sha(out/'v2'/n) for n in NAMES},'firmware_modified':False,'native_settings_plugin_included':False,'gear_mapping_verified':False}
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 return manifest
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('old-kit','current-resident','resident','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.old_kit,a.current_resident,a.resident,a.worker,a.runtime,a.output),indent=2))
