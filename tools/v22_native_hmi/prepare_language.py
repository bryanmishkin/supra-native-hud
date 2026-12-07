#!/usr/bin/env python3
"""Create a separate, exact-identity English resource-context fixture."""
import argparse, hashlib, json
from pathlib import Path
SOURCE = "758a2873179a4450f5e2c9a1ffc0a5dbe68ac182ed839b27c38432df8692ce15"
OUTPUT = "63e6fb870506a93b3359054741531f471e6329aff966d9c0b36561c7c7fa32b0"
def prepare(data):
    if hashlib.sha256(data).hexdigest() != SOURCE:
        raise ValueError("Unqualified original libhmidb input")
    result = bytearray(data)
    for offset in (0x84b3c, 0x84e88):
        if result[offset:offset+4] != bytes.fromhex("0000e0e3"):
            raise ValueError("Unexpected native instruction")
        result[offset:offset+4] = bytes.fromhex("0200a0e3")
    if hashlib.sha256(result).hexdigest() != OUTPUT:
        raise ValueError("Output differs from tested fixture")
    return bytes(result)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();data=prepare(a.source.read_bytes())
    with a.output.open("xb") as f:f.write(data)
    print(json.dumps(dict(source_sha256=SOURCE,output_sha256=OUTPUT,
        language=2,observed_native_text="en-UK.txt",scope="Disposable emulator only")))
if __name__ == "__main__":main()
