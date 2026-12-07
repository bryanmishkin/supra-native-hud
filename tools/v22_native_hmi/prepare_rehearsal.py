#!/usr/bin/env python3
"""Prepare source for the emulator-only native action/persistence rehearsal."""
import argparse,hashlib,json,re,shutil
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument("output",type=Path);a=p.parse_args()
repo=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
source=(repo/"tools/v2_native_settings.cpp").read_bytes()
expected="a208db058ff8e419858d1770f268267cb0c0cccff62ccc00552e6a30e9880f1f"
if hashlib.sha256(source).hexdigest()!=expected:raise ValueError("Production source changed; review rehearsal first")
a.output.mkdir(parents=True,exist_ok=False)
shutil.copytree(repo/"src",a.output/"include")
s=source.decode()
for name in ["toggleEnabled","rpmFocus","previewRpm","saveRpm","toggleDashboard","focus","toggle"]:
    s,n=re.subn(r"(bool "+name+r"\([^\n{]*\)\{)",lambda m:m.group(1)+'printf("SUPRA_NATIVE_CALLBACK '+name+'\\n");fflush(stdout);',s)
    if n!=1:raise ValueError("Ambiguous callback: "+name)
(a.output/"v2_native_settings.cpp").write_text(s)
s=(here/"rehearsal.cpp").read_text().replace('#include "../v2_native_settings.cpp"','#include "v2_native_settings.cpp"')
(a.output/"v22_native_menu_rehearsal.cpp").write_text(s)
print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in a.output.glob("*.cpp")},indent=2))
