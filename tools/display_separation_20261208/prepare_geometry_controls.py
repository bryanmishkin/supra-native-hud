#!/usr/bin/env python3
"""Append a one-column geometry control to generated230px source frames.

This uses the existing Python RLE codec for an experimental231px request.
Production C++ width guards remain unchanged. No network operation occurs.
"""
import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--frames",type=Path,required=True)
    a=p.parse_args()
    sys.path.insert(0,str(a.repo/"tools"))
    from ric_rle32 import encode_bgra,decode_bgra,swap_red_blue
    source_rows=list(csv.DictReader((a.frames/"frames.csv").open()))
    rows={r["key"]:r for r in source_rows}
    receipt=[]
    for index in (14,15):
        key=f"wide-{index:03d}"
        source=(a.frames/(key+".bgra")).read_bytes()
        assert len(source)==230*36*4
        raw=b"".join(source[y*920:(y+1)*920]+b"\0\0\0\xff" for y in range(36))
        encoded=encode_bgra(swap_red_blue(raw))
        assert decode_bgra(encoded,231*36)==swap_red_blue(raw)
        newkey=f"geometry231-{index:03d}"
        for suffix,data in ((".bgra",raw),(".rle",encoded)):
            path=a.frames/(newkey+suffix)
            assert not path.exists()
            path.write_bytes(data)
        row=dict(rows[key],key=newkey,width="231",source="derived_current230_plus_opaque_black_right_column")
        source_rows.append(row)
        receipt.append({"key":newkey,"source_key":key,"source_sha256":hashlib.sha256(source).hexdigest(),
                        "raw_sha256":hashlib.sha256(raw).hexdigest(),"rle_sha256":hashlib.sha256(encoded).hexdigest(),
                        "scope":"Experimental geometry only. Existing Python codec; no production width guard changes."})
    output=io.StringIO()
    writer=csv.DictWriter(output,fieldnames=list(source_rows[0]))
    writer.writeheader();writer.writerows(source_rows)
    (a.frames/"frames.csv").write_text(output.getvalue())
    (a.frames/"geometry-control-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"derived_geometry_controls":len(receipt),"production_guards_changed":False}))

if __name__=="__main__":
    main()
