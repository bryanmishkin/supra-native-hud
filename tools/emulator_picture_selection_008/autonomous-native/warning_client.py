"""Observe factory CC request/visibility and early START admission, without guest writes.

This deliberately does not assume START acknowledgment means the widget exists.
Snapshots establish observed state only, not automatic priority correctness.
"""
import json, os, struct, time
from qmp_read import QMP
from heap_stats import PHYSICAL_BIAS

def exercise(ctx):
    out, exchange, shot = (ctx[k] for k in ('out', 'exchange', 'shot'))
    q = QMP(ctx['qmp_path'], out/'qmp-commands.jsonl')
    rows = []
    def read(va, size, name):
        return q.read(PHYSICAL_BIAS + va, size, out/(name+'.bin'))
    def sample(i):
        # HmiCcHud ReqShow/ReqHide use table slot4; its +4 pointer is the 2D node.
        raw = read(0x2053ebc + 4*12, 12, f'cc-slot-{i:04d}')
        node3, node2, request = struct.unpack('<III', raw)
        visible = None
        if 0x1000000 <= node2 < 0x3000000:
            visible = read(node2 + 0x36, 1, f'cc-visible-{i:04d}')[0]
        flags = read(0x23924f5, 0x86, f'cc-flags-{i:04d}')
        row = dict(seconds=time.monotonic()-ctx['start'], requested=request & 255,
                   node2=hex(node2), node3=hex(node3), visible=visible,
                   cc_active=flags[0], cc_alternate=flags[0x85])
        if i % 4 == 0:
            heap = read(0x1000000, 0x1000000, f'discover-{i:04d}')
            magic = struct.pack('<I', 0x33445548)
            candidates=[]; offset=0
            while True:
                at=heap.find(magic, offset)
                if at < 0: break
                offset=at+1
                if at >= 0x30 and at+20 <= len(heap):
                    values=struct.unpack_from('<5I',heap,at)
                    if values[1]==1 and values[2]==0x1000000+at-0x30 and struct.unpack_from('<I',heap,at-0x30)[0]==0x607f20:
                        candidates.append(dict(address=hex(0x1000000+at),phase=values[3],frames=values[4]))
            row['custom_states']=candidates
        shot(f'warning-{i:04d}')
        rows.append(row)
        with (out/'warning-observations.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
        if i % 8 == 0: print(json.dumps(row),flush=True)
    try:
        sample(0)
        if os.environ.get('AUTONATIVE_WARNING_CONTROL') != '1':
            exchange(bytes.fromhex('3101a1025c000000'))
        begun=time.monotonic();i=1
        while time.monotonic()-begun < float(os.environ.get('AUTONATIVE_DURATION','65')):
            sample(i);i+=1;time.sleep(.25)
    finally:
        exchange(bytes.fromhex('3102a102'));time.sleep(4);shot('warning-cleared')
        q.close()
        (out/'warning-observer-report.json').write_text(json.dumps(dict(samples=len(rows),factory_only=os.environ.get('AUTONATIVE_WARNING_CONTROL')=='1',scope='Read-only native request/visibility observations. Custom case sends one external START; factory-only control sends none. No priority pass claimed; no debugger or per-frame host writes.'),indent=2)+'\n')
