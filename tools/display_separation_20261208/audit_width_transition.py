#!/usr/bin/env python3
"""Verify230A ->231B ->230C placement from saved pixels and actual requests.

This is additional placement evidence. It preserves the original strict
classification and reports target-display framing differences explicitly.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

def sha(data):
    return hashlib.sha256(data).hexdigest()

def count_diff(a,b):
    assert a.size==b.size
    return int(np.any(np.asarray(a)!=np.asarray(b),axis=2).sum())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",type=Path,required=True)
    p.add_argument("--frames",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():
        raise ValueError("Refusing existing output")
    result_bytes=(a.run/"result.json").read_bytes()
    result=json.loads(result_bytes)
    assert result["execution_pass"] and len(result["cases"])==1
    case=result["cases"][0]
    assert case["name"]=="continuous-width-230-231-230"
    assert len(case["phases"])==3
    widths=[]
    base={d:Image.open(a.run/("baseline-"+d+".png")).convert("RGB") for d in ("hud","cluster")}
    phases=[]
    for phase in case["phases"]:
        assert len(phase["sources"])==1 and phase["stable_observations"]>=3
        key=phase["sources"][0]
        identity=result["source_frames"][key]
        raw=(a.frames/(key+".bgra")).read_bytes()
        assert sha(raw)==identity["raw_sha256"]
        width=int(identity["row"]["width"]);height=int(identity["row"]["height"])
        widths.append(width);assert height==36
        source=Image.frombytes("RGBA",(width,height),raw,"raw","BGRA").convert("RGB")
        outputs={}
        for display in ("hud","cluster"):
            info=phase["captures"][display]
            data=(a.run/info["file"]).read_bytes();assert sha(data)==info["png_sha256"]
            image=Image.open(a.run/info["file"]).convert("RGB")
            assert sha(image.tobytes())==info["rgb_sha256"]
            matches=phase["complete_source_matches"][display][key]
            for rectangle in matches:
                assert image.crop(rectangle).size==source.size
                assert image.crop(rectangle).tobytes()==source.tobytes()
            changed=count_diff(image,base[display])
            assert changed==phase["differences_from_factory"][display]["pixels"]
            mask=np.any(np.asarray(image)!=np.asarray(base[display]),axis=2)
            for left,top,right,bottom in matches:mask[top:bottom,left:right]=False
            assert int(mask.sum())==phase["pixels_changed_outside_complete_sources"][display]
            outputs[display]={"complete_source_rectangles":matches,"full_baseline_difference_pixels":changed,
                              "outside_source_difference_pixels":int(mask.sum()),
                              "capture":info["file"]}
        phases.append({"phase":phase["phase"],"key":key,"width":width,
                       "source_sha256":sha(raw),"original_strict_classification":phase["classification"],
                       "original_strict_goal_met":phase["goal_met"],"displays":outputs})
    assert widths==[230,231,230]
    assert len({x["source_sha256"] for x in phases})==3
    for index in (0,2):
        assert phases[index]["displays"]["hud"]["complete_source_rectangles"]
        assert phases[index]["displays"]["cluster"]["complete_source_rectangles"]
    assert phases[1]["displays"]["cluster"]["complete_source_rectangles"]
    assert phases[1]["displays"]["hud"]["full_baseline_difference_pixels"]==0
    # Inspect actual saved requests, not only the client-reported model object.
    packet_rows=[]
    road_bodies=[]
    for index in range(3):
        tx=[t for t in result["transactions"] if t["case"]==case["name"] and t["phase"]==index]
        methods=[t["method"] for t in tx]
        if index:
            assert methods==[2,3,2,14,8,2],methods
        roads=[]
        for row in tx:
            packet=(a.run/f"request-{row['sequence']:04d}.bin").read_bytes()
            service,method,size,client,sequence,proto,version,kind,rc=struct.unpack(">HHIHHBBBB",packet[:16])
            assert service==0xb006 and method==row["method"] and size==len(packet)-8
            assert sha(packet[16:])==row["body_sha256"]
            response=(a.run/f"response-{row['sequence']:04d}.bin").read_bytes()
            assert response[:4]==packet[:4] and response[8:14]==packet[8:14] and response[14:16]==b"\x80\0"
            if method==14:roads.append(packet[16:])
        assert len(roads)==1
        road_bodies.append(roads[0])
        packet_rows.append({"phase":index,"methods":methods,"selection_body_sha256":sha(roads[0])})
    assert all(len(b)==38 for b in road_bodies)
    assert [struct.unpack_from(">I",b,32)[0] for b in road_bodies]==[0x01000009,0x01000008,0x01000009]
    normalized=[b[:32]+b"\0\0\0\0"+b[36:] for b in road_bodies]
    assert normalized[0]==normalized[1]==normalized[2]
    last=Image.open(a.run/phases[2]["displays"]["cluster"]["capture"]).convert("RGB")
    background=[]
    for phase in phases:
        actual=Image.open(a.run/phase["displays"]["cluster"]["capture"]).convert("RGB")
        mask=np.any(np.asarray(actual)!=np.asarray(last),axis=2)
        for candidate in (phase,phases[2]):
            for left,top,right,bottom in candidate["displays"]["cluster"]["complete_source_rectangles"]:
                mask[top:bottom,left:right]=False
        background.append({"phase":phase["phase"],"pixels_different_from_final230_control_outside_union_of_sources":int(mask.sum())})
    cleanup={}
    for d in base:
        image=Image.open(a.run/("final-cleared-"+d+".png")).convert("RGB")
        cleanup[d]=count_diff(image,base[d]);assert cleanup[d]==0
    proof={"sequence_placement_pass":True,"sequence":"230A both ->231B complete cluster with entire HUD baseline ->230C both",
           "source_result_sha256":sha(result_bytes),"phases":phases,"phase_request_methods":packet_rows,
           "no_graph_withdrawal_between_phases":True,"all_non_resource_RoadInfo_fields_identical":True,
           "cluster_background_comparison":background,"full_display_cleanup_difference_pixels":cleanup,
           "original_strict_results_preserved":True,
           "scope":"Unmodified normal B006 graph; synthetic current-renderer sources. Demonstrates reversible cluster-only source placement at231px in this receiver setup. Cluster framing is explicitly retained and quantified. Not an explicit display selector, HUD-only mode, native menu setting, vehicle result, or physical timing claim."}
    a.output.write_text(json.dumps(proof,indent=2)+"\n")
    print(json.dumps({k:v for k,v in proof.items() if k not in ("phases","phase_request_methods")}))

if __name__=="__main__":
    main()
