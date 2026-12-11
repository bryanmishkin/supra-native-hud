#!/usr/bin/env python3
"""Reproduce the offline11December factory telemetry comparison in a new directory.

The private lab is the retained project archive containing outputs/ and work/.
No network, firmware edits, installation, or target-service operations.
"""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

DSI_SHA='adec5e17c4f4f4826de2eeee2aa2f3c5bf27de7e8edc3e107b79fa2ca6a88c10'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--private-lab',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--cxx',default='c++')
    a=p.parse_args();lab=a.private_lab.resolve();out=a.output.resolve()
    repo=Path(__file__).resolve().parents[1]
    out.mkdir(parents=True,exist_ok=False)
    inputs={
        'hmi':lab/'outputs/continuous-live-2026-11-16/HmiMain3D',
        'hmibase':lab/'outputs/car-session-return/runtime/libhmibase.so',
        'dsi':lab/'outputs/car-session-return/runtime/libsys_dsi_colibry.cpp-ne.so.8',
        'receiver':lab/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin',
        'jacinto':lab/'outputs/v3-most-backend-2026-12-03/supra-jacinto-boot-files/supra-JacintoBoot-0-expanded/bin/HUJacintoStage1',
        'original_log':lab/'outputs/v1-repeat-cold-failure-2026-11-17/ten-minute-boot/engine-speed-unplugged.log',
    }
    def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    receipts={k:dict(path=str(v),sha256=digest(v),bytes=v.stat().st_size) for k,v in inputs.items()}
    assert receipts['dsi']['sha256']==DSI_SHA
    result=dict(scope='Isolated original ARM functions and actual host feed at modeled boundaries; no full head-unit or target transport execution',
                python=sys.version,platform=platform.platform(),inputs=receipts,steps=[])
    def run(name,cmd):
        start=time.monotonic()
        proc=subprocess.run([str(x) for x in cmd],cwd=repo,capture_output=True,timeout=60)
        (out/(name+'.stdout')).write_bytes(proc.stdout);(out/(name+'.stderr')).write_bytes(proc.stderr)
        result['steps'].append(dict(name=name,command=[str(x) for x in cmd],returncode=proc.returncode,elapsed_seconds=time.monotonic()-start))
        (out/'execution.json').write_text(json.dumps(result,indent=2)+'\n')
        assert proc.returncode==0,f'{name} failed; retained stdout/stderr in {out}'
    py=sys.executable
    run('native-lifecycle',[py,'tools/verify_factory_property_lifecycle.py','--hmi',inputs['hmi'],'--output',out/'native-lifecycle.json'])
    run('native-wire',[py,'tools/emulate_factory_sport_wire.py',inputs['hmi'],inputs['hmibase'],'--output',out/'native-wire.json'])
    run('native-values',[py,'tools/emulate_factory_sport_values.py',inputs['hmi'],'--output',out/'native-values.json'])
    run('native-dsi-send',[py,'tools/verify_factory_dsi_send_argument.py','--library',inputs['dsi'],'--expected-sha256',DSI_SHA,'--output',out/'native-dsi-send.json'])
    run('source-age',[py,'tools/audit_rpm_source_age.py','--workspace',lab,'--out',out/'source-age'])
    run('receiver-speed-sign',[py,'tools/verify_hud_speed_sign_inputs_008.py','--image',inputs['receiver'],'--output',out/'receiver-speed-sign.json'])
    common=[a.cxx,'-std=gnu++98','-Wall','-Wextra','-pthread','-DSUPRA_V22','-DSUPRA_FACTORY_RPM_FAST','-DSUPRA_FACTORY_RPM_POLL_MS=10','-Ivendor/nbt/src','-Isrc']
    run('compiler-version',[a.cxx,'--version'])
    for name,source in [('host-patterns','tests/test_factory_telemetry_patterns.cpp'),('fast-rpm','tests/test_fast_factory_rpm.cpp')]:
        run(name+'-build',common+[source,'-o',out/name])
        run(name,[out/name])
    assert all(digest(inputs[k])==v['sha256'] for k,v in receipts.items()),'Original input changed'
    source_paths=['tools/run_factory_telemetry_patterns.py','tools/verify_factory_property_lifecycle.py','tools/verify_factory_dsi_send_argument.py',
                  'tools/emulate_factory_sport_wire.py','tools/emulate_factory_sport_values.py','tools/audit_rpm_source_age.py','tools/verify_hud_speed_sign_inputs_008.py',
                  'tests/test_factory_telemetry_patterns.cpp','tests/test_fast_factory_rpm.cpp','tests/test_factory_sport_feed.cpp','src/factory_rpm.cpp',
                  'src/factory_rpm.hpp','src/factory_sport_readings.hpp','src/factory_diagnostics.hpp','vendor/nbt/src/dsi_client.cpp','vendor/nbt/src/most/ids.hpp']
    result['source_sha256']={s:digest(repo/s) for s in source_paths}
    result['passed']=True
    (out/'execution.json').write_text(json.dumps(result,indent=2)+'\n')
    manifest={str(f.relative_to(out)):dict(bytes=f.stat().st_size,sha256=digest(f)) for f in sorted(out.rglob('*')) if f.is_file()}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    assert all((out/k).stat().st_size==v['bytes'] and digest(out/k)==v['sha256'] for k,v in manifest.items())
    print(json.dumps(dict(passed=True,steps=len(result['steps']),manifest_files=len(manifest),output=str(out))))


if __name__=='__main__':main()
