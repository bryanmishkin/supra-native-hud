#!/usr/bin/env python3
"""Read-only exact008 HMI heap accounting, derived from native0x193550.

Reader is a callable (virtual_address, size)->bytes over an immutable snapshot.
No guest call, debugger attachment, allocation or write is performed. Live QMP
snapshots may race allocations: inconsistency raises ValueError for retry; it
must not be interpreted as a leak or silently converted to zero usage.
"""
import argparse,json,struct
from pathlib import Path

GLOBAL=0x11527ec
STATE=GLOBAL+0x18
SEGMENT_HEAD=STATE+0x1c0
HIGH_WATER=0x20529e0
PHYSICAL_BIAS=0x197f0000


def word(reader,address):
    raw=reader(address,4)
    if len(raw)!=4:raise ValueError(f'Short heap read at {address:#x}')
    return struct.unpack('<I',raw)[0]


def segments(reader):
    """Return segment capture ranges from a header snapshot; bounded linked list."""
    p=SEGMENT_HEAD;seen=set();result=[]
    while p:
        if p in seen or len(seen)>=32:raise ValueError('Heap segment chain cycle/limit')
        seen.add(p)
        base,size,nxt,flags=struct.unpack('<4I',reader(p,16))
        if not base or not 16<=size<=0x10000000 or base+size>0x100000000:
            raise ValueError('Invalid heap segment extent')
        result.append(dict(descriptor=p,base=base,size=size,flags=flags))
        p=nxt
    return result


def heap_stats(reader,max_chunks=1000000):
    """Mirror native dlmalloc-style walk and retain consistency diagnostics.

    `managed_bytes` and `in_use_bytes` match native diagnostic fields on the
    verified retained snapshot. `footprint_bytes` is allocator-managed mapped
    memory, which can stay at its peak after all temporary objects are freed.
    This accounts the HMI heap, not GPU/device-driver pools or all system heaps.
    """
    if not word(reader,GLOBAL):raise ValueError('HMI heap not initialized')
    top=word(reader,STATE+0x18);topsize=word(reader,STATE+0xc)
    footprint=word(reader,STATE+0x1b0);maximum=word(reader,STATE+0x1b4)
    if not top or topsize>footprint or footprint>maximum:
        raise ValueError('Inconsistent heap top/footprint counters')
    layout=segments(reader)
    free=topsize+0x28;managed=free;free_chunks=1;used_chunks=0;count=0
    walked=[];seen_chunks=set()
    for seg in layout:
        start,end=seg['base'],seg['base']+seg['size']
        current=start+(-(start+8)&7)
        segment_chunks=0
        while start<=current<end and current!=top:
            if current+8>end:raise ValueError('Truncated heap chunk header')
            head=word(reader,current+4)
            if head==7:break
            size=head&~7
            if size<8 or size%8 or current+size>end:
                raise ValueError(f'Invalid/racing chunk size at {current:#x}: {head:#x}')
            if current in seen_chunks:raise ValueError('Overlapping heap segments')
            seen_chunks.add(current);count+=1;segment_chunks+=1
            if count>max_chunks:raise ValueError('Heap chunk bound exceeded')
            managed+=size
            if head&3==1:free+=size;free_chunks+=1
            else:used_chunks+=1
            current+=size
        walked.append(dict(**seg,chunks=segment_chunks,stopped_at=current,contains_top=start<=top<end))
    if free>footprint or managed>footprint:
        raise ValueError('Inconsistent/racing aggregate heap accounting')
    # Ensure the accounting control words and segment list did not change while
    # the reader assembled its snapshot. Per-chunk mutations can still race:
    # callers should retain/retry samples rather than claim atomicity.
    if (top,topsize,footprint,maximum)!=(word(reader,STATE+0x18),word(reader,STATE+0xc),word(reader,STATE+0x1b0),word(reader,STATE+0x1b4)) or layout!=segments(reader):
        raise ValueError('Heap control state changed during sample')
    return dict(managed_bytes=managed,in_use_bytes=footprint-free,
                free_bytes=free,top_free_bytes=topsize,footprint_bytes=footprint,
                maximum_footprint_bytes=maximum,used_chunk_count=used_chunks,
                free_chunk_count=free_chunks,walked_chunks=count,segments=walked,
                scope='HMI heap only; no GPU/device-pool or complete-system accounting',
                atomic_snapshot_proven=False)


def snapshot_reader(data,base):
    def read(address,size):
        offset=address-base
        if offset<0 or offset+size>len(data):raise ValueError(f'Address outside snapshot: {address:#x}+{size:#x}')
        return data[offset:offset+size]
    return read


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--base',type=lambda x:int(x,0),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=heap_stats(snapshot_reader(a.snapshot.read_bytes(),a.base));a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
