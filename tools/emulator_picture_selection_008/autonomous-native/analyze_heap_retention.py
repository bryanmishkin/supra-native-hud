#!/usr/bin/env python3
"""Compare allocated HMI chunks in saved snapshots; no live emulator connection."""
import argparse
import json
from pathlib import Path
from heap_stats import heap_stats, segments, snapshot_reader, word, STATE


def used_chunks(path, base=0x1000000):
    reader=snapshot_reader(path.read_bytes(),base)
    heap_stats(reader)  # validate the complete layout before enumerating it
    top=word(reader,STATE+0x18);result={}
    for seg in segments(reader):
        address=seg['base']+(-(seg['base']+8)&7)
        while address<seg['base']+seg['size'] and address!=top:
            head=word(reader,address+4)
            if head==7:break
            size=head&~7
            if head&3!=1:
                result[address]=dict(address=hex(address),size=size,prefix=reader(address+8,min(size-8,48)).hex())
            address+=size
    return result


def compare(before,after):
    b,f=used_chunks(before),used_chunks(after)
    return dict(added=[v for a,v in f.items() if a not in b or b[a]['size']!=v['size']],
                removed=[v for a,v in b.items() if a not in f or f[a]['size']!=v['size']],
                limit='Same-address, same-size reuse is not identified; chunk identity is not object lifetime proof.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before',type=Path);p.add_argument('after',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=compare(a.before,a.after);a.output.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
