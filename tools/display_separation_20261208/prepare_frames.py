#!/usr/bin/env python3
"""Build current C++ source-rendered routing fixtures and record identities.

This packages the already executed generation steps into a portable entry point.
It performs no network operation and does not change production width guards.
"""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument("--output",type=Path,required=True,help="New work directory")
    p.add_argument("--compiler",default="g++")
    p.add_argument("--disable-leak-check",action="store_true",
                   help="Explicitly disable unsupported LeakSanitizer; keep ASan/UBSan")
    a=p.parse_args()
    a.repo=a.repo.resolve();a.output=a.output.resolve()
    a.output.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent
    binary=a.output/"render-routing-frames"
    frames=a.output/"frames"
    command=[a.compiler,"-std=c++98","-O1","-g","-fsanitize=address,undefined",
             "-fno-omit-frame-pointer","-DSUPRA_V22","-I"+str(a.repo/"src"),
             str(here/"render_routing_frames.cpp"),str(a.repo/"src/tach_bitmap.cpp"),
             str(a.repo/"src/hud_core.cpp"),str(a.repo/"src/standalone_wire.cpp"),
             "-o",str(binary)]
    env=dict(os.environ)
    env["ASAN_OPTIONS"]="detect_leaks=%d:halt_on_error=1"%(0 if a.disable_leak_check else 1)
    env["UBSAN_OPTIONS"]="halt_on_error=1:print_stacktrace=1"
    commands=[command,[str(binary),str(frames)],
              [sys.executable,str(here/"prepare_geometry_controls.py"),"--repo",str(a.repo),"--frames",str(frames)]]
    executions=[]
    for index,cmd in enumerate(commands):
        result=subprocess.run(cmd,cwd=a.repo,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        (a.output/f"{index}.stdout").write_bytes(result.stdout)
        (a.output/f"{index}.stderr").write_bytes(result.stderr)
        executions.append({"command":cmd,"exit":result.returncode})
        if result.returncode:
            (a.output/"generation-failure.json").write_text(json.dumps({"runs":executions},indent=2)+"\n")
            raise SystemExit(result.returncode)
    rows=list(csv.DictReader((frames/"frames.csv").open()))
    sources=[a.repo/"src"/name for name in
             ("tach_bitmap.cpp","tach_bitmap.hpp","v23_bitmap.inc","hud_core.cpp","hud_core.hpp","standalone_wire.cpp","standalone_wire.hpp")]
    sources+=[here/"render_routing_frames.cpp",here/"prepare_geometry_controls.py"]
    receipt={"source_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=a.repo,text=True).strip(),
             "compiler":subprocess.check_output([a.compiler,"--version"],text=True).splitlines()[0],
             "executions":executions,"leak_check_disabled":a.disable_leak_check,
             "source_sha256":{str(path):digest(path) for path in sources},
             "frames":{r["key"]:{"row":r,"raw_sha256":digest(frames/(r["key"]+".bgra")),
                               "rle_sha256":digest(frames/(r["key"]+".rle"))} for r in rows},
             "scope":"Offline C++98 HudCore/render/RLE generation;231px geometry derivatives use existing Python codec. No receiver or vehicle execution."}
    (a.output/"generation-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"frames":len(rows),"output":str(a.output),"source_commit":receipt["source_commit"]}))

if __name__=="__main__":
    main()
