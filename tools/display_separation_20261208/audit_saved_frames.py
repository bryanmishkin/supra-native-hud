#!/usr/bin/env python3
"""Reopen saved output and independently check every declared exact match."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",type=Path,required=True)
    p.add_argument("--frames",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():
        raise ValueError("Refusing existing audit")
    report=json.loads((a.run/"result.json").read_text())
    rows={r["key"]:r for r in csv.DictReader((a.frames/"frames.csv").open())}
    baselines={d:Image.open(a.run/("baseline-"+d+".png")).convert("RGB") for d in ("hud","cluster")}
    source={}
    for key,identity in report["source_frames"].items():
        raw=(a.frames/(key+".bgra")).read_bytes()
        rle=(a.frames/(key+".rle")).read_bytes()
        assert sha(raw)==identity["raw_sha256"] and sha(rle)==identity["rle_sha256"]
        size=(int(rows[key]["width"]),int(rows[key]["height"]))
        im=Image.frombytes("RGBA",size,raw,"raw","BGRA").convert("RGB")
        assert sha(im.tobytes())==identity["rgb_sha256"]
        source[key]=im
    checks=[]
    for case in report["cases"]:
        for phase in case["phases"]:
            pair={}
            for display in ("hud","cluster"):
                capture=phase["captures"][display]
                file=a.run/capture["file"]
                assert sha(file.read_bytes())==capture["png_sha256"]
                actual=Image.open(file).convert("RGB")
                assert list(actual.size)==capture["size"]
                assert sha(actual.tobytes())==capture["rgb_sha256"]
                assert actual.size==baselines[display].size
                mask=np.any(np.asarray(actual)!=np.asarray(baselines[display]),axis=2)
                difference=int(mask.sum())
                assert difference==phase["differences_from_factory"][display]["pixels"]
                found={}
                for key in phase["sources"]:
                    rectangles=phase["complete_source_matches"][display][key]
                    for rectangle in rectangles:
                        assert actual.crop(rectangle).size==source[key].size
                        assert actual.crop(rectangle).tobytes()==source[key].tobytes()
                        left,top,right,bottom=rectangle
                        mask[top:bottom,left:right]=False
                    found[key]=len(rectangles)
                outside=int(mask.sum())
                assert outside==phase["pixels_changed_outside_complete_sources"][display]
                pair[display]={"verified_complete_source_matches":found,"pixels_different_from_factory":difference,
                               "pixels_different_outside_source_rectangles":outside}
            if phase["goal_met"]:
                target=phase["goal"]
                if target in ("hud_only","cluster_only"):
                    selected="hud" if target=="hud_only" else "cluster"
                    other="cluster" if selected=="hud" else "hud"
                    assert pair[other]["pixels_different_from_factory"]==0
                    assert pair[selected]["pixels_different_outside_source_rectangles"]==0
                    assert all(pair[selected]["verified_complete_source_matches"].values())
                elif target=="both":
                    assert all(all(pair[d]["verified_complete_source_matches"].values()) for d in pair)
                assert phase["stable_observations"]>=3
            checks.append({"case":case["name"],"phase":phase["phase"],"goal":phase["goal"],
                           "recorded_goal_met":phase["goal_met"],"displays":pair})
    cleanup={}
    for d in ("hud","cluster"):
        cleared=Image.open(a.run/("final-cleared-"+d+".png")).convert("RGB")
        assert cleared.size==baselines[d].size
        count=int(np.any(np.asarray(cleared)!=np.asarray(baselines[d]),axis=2).sum())
        cleanup[d]=count
        assert (count==0)==report["whole_display_restored"][d]
    result={"saved_file_audit_pass":True,"source_identity_count":len(source),"phase_count":len(checks),
            "phases":checks,"final_cleanup_pixels":cleanup,
            "execution_pass_recorded":report["execution_pass"],
            "scope":"Reopens captured files, verifies source/capture identities, every declared full-image rectangle, entire non-target baseline and all outside-source differences. It does not reconstruct unrecorded times or claim completeness of template searches."}
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="phases"}))

if __name__=="__main__":
    main()
