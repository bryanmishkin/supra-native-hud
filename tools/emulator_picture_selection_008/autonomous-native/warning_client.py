"""Observe factory CC request/visibility and early START admission, without guest writes.

This deliberately does not assume START acknowledgment means the widget exists.
Snapshots establish observed state only, not automatic priority correctness.
"""
import json, os, struct, time, hashlib
from pathlib import Path
from qmp_read import QMP
from heap_stats import PHYSICAL_BIAS

def exercise(ctx):
    out, exchange, shot = (ctx[k] for k in ('out', 'exchange', 'shot'))
    q = QMP(ctx['qmp_path'], out/'qmp-commands.jsonl')
    manifest = json.loads((Path(os.environ['AUTONATIVE_BUILD'])/'patches.json').read_text())
    rows = []
    arm_ready=0
    known_state=None
    def read(va, size, name):
        return q.read(PHYSICAL_BIAS + va, size, out/(name+'.bin'))
    def sample(i):
        nonlocal arm_ready,known_state
        # HmiCcHud ReqShow/ReqHide use table slot4; its +4 pointer is the 2D node.
        request_read_started_ns=time.time_ns()
        raw = read(0x2053ebc + 4*12, 12, f'cc-slot-{i:04d}')
        request_read_finished_ns=time.time_ns()
        node3, node2, request = struct.unpack('<III', raw)
        visible = None
        if 0x1000000 <= node2 < 0x3000000:
            visible = read(node2 + 0x36, 1, f'cc-visible-{i:04d}')[0]
        flags = read(0x23924f5, 0x48f, f'cc-flags-{i:04d}')
        row = dict(seconds=time.monotonic()-ctx['start'], requested=request & 255,
                   node2=hex(node2), node3=hex(node3), visible=visible,
                   cc_active=flags[0], cc_alternate=flags[0x85],
                   cc_message_id=int.from_bytes(flags[0x12f:0x131],'little'),
                   cc_message_mode=flags[0x12f+62],cc_message_flag=flags[0x12f+63],
                   cc_id_cache=int.from_bytes(flags[0x48d:0x48f],'little'))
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
                        size=manifest['state']['bytes']
                        decoded=dict(zip(manifest['state']['fields'],struct.unpack_from('<'+'I'*(size//4),heap,at)))
                        candidates.append(dict(address=hex(0x1000000+at),phase=values[3],frames=values[4],state=decoded))
            row['custom_states']=candidates
            if len(candidates)==1:known_state=int(candidates[0]['address'],16)
        if known_state is not None:
            snapshot=read(known_state,manifest['state']['bytes'],f'live-state-{i:04d}')
            row['live_state']=dict(zip(manifest['state']['fields'],struct.unpack('<'+'I'*(len(snapshot)//4),snapshot)))
            row['live_state_finished_ns']=time.time_ns()
            widget=known_state-0x30
            nodes=struct.unpack('<II',read(widget+0x28,8,f'custom-nodes-{i:04d}'))
            row['custom_node_visibility']=[]
            for ni,node in enumerate(nodes):
                assert 0x1000000<=node<0x3000000
                row['custom_node_visibility'].append(read(node+0x36,1,f'custom-visible-{i:04d}-{ni}')[0])
            row['visibility_read_finished_ns']=time.time_ns()
        # Read each atomically-renamed PNG through one descriptor, retaining its
        # actual export timestamp. A copied filename timestamp is not evidence
        # that the displayed frame postdates the separately sampled request.
        row['request_read_started_ns']=request_read_started_ns
        row['request_read_finished_ns']=request_read_finished_ns
        row['capture_exports']={}
        for display in ('hud','cluster'):
            source=ctx['work']/f'supra-mid/out/{display}.png'
            with source.open('rb') as f:
                blob=f.read();stat=os.fstat(f.fileno())
            (out/f'warning-{i:04d}-{display}.png').write_bytes(blob)
            row['capture_exports'][display]=dict(mtime_ns=stat.st_mtime_ns,
                sampled_ns=time.time_ns(),sha256=hashlib.sha256(blob).hexdigest(),
                predates_request_sample=stat.st_mtime_ns<request_read_started_ns)

        if os.environ.get('AUTONATIVE_WARNING_ARM_FILE') and row.get('custom_states'):
            from PIL import Image
            from expected import decode_frame,expected_frame
            candidates=row['custom_states']
            ready=len(candidates)==1 and candidates[0]['phase']==1 and candidates[0]['frames']>=150 and row['requested']==0 and row['visible']==0
            if ready:
                crop=Image.open(out/f'warning-{i:04d}-hud.png').convert('RGB').crop((36,54,444,186))
                try:
                    frame=decode_frame(crop)
                    ready=crop.tobytes()==expected_frame(frame).convert('RGB').tobytes()
                except ValueError:ready=False
            arm_ready=arm_ready+1 if ready else 0
            arm=Path(os.environ['AUTONATIVE_WARNING_ARM_FILE'])
            if arm_ready>=3 and not arm.exists():
                arm.write_text(json.dumps(dict(index=i,seconds=row['seconds'],verified_custom_frame=frame,consecutive_ready_discoveries=arm_ready))+'\n')
                row['peripheral_stimulus_armed']=True
        rows.append(row)
        with (out/'warning-observations.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
        if i % 8 == 0:
            brief=dict(row)
            if 'custom_states' in brief:brief['custom_states']=[{k:v for k,v in s.items() if k!='state'} for s in brief['custom_states']]
            print(json.dumps(brief),flush=True)
    try:
        sample(0)
        if os.environ.get('AUTONATIVE_WARNING_CONTROL') != '1':
            exchange(bytes.fromhex('3101a1025c000000'))
        begun=time.monotonic();i=1
        while time.monotonic()-begun < float(os.environ.get('AUTONATIVE_DURATION','65')):
            sample(i);i+=1;time.sleep(.25)
    finally:
        exchange(bytes.fromhex('3102a102'));time.sleep(4);shot('warning-cleared')
        # Capture full ownership state after STOP as well as the visible cleanup.
        read(0x1000000,0x1000000,'warning-cleared-heap')
        q.close()
        (out/'warning-observer-report.json').write_text(json.dumps(dict(samples=len(rows),factory_only=os.environ.get('AUTONATIVE_WARNING_CONTROL')=='1',scope='Read-only native request/visibility observations. Custom case sends one external START; factory-only control sends none. No priority pass claimed; no debugger or per-frame host writes.'),indent=2)+'\n')
