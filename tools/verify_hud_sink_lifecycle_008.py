#!/usr/bin/env python3
"""Offline exact008 sink request/completion replay; no network or code changes."""
import argparse, hashlib, json, struct
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_C1_C0_2, UC_ARM_REG_FPEXC
from verify_hud_asset_package_008 import Native, SHA

APP, SINK, INPUT = 0x242aae0, 0x3001000, 0x3002000

class SinkReplay(Native):
    def __init__(self, code):
        self.sent, self.published = [], []
        super().__init__(code)
        self.u.mem_map(0x2400000, 0x100000)
        self.u.reg_write(UC_ARM_REG_C1_C0_2, 0xf00000)
        self.u.reg_write(UC_ARM_REG_FPEXC, 0x40000000)
        self.words(SINK + 4, 0x51aa9c)  # native secondary vtable
        self.u.mem_write(APP, b'\2\1')
        self.words(APP + 4, SINK + 4)
        self.u.mem_write(SINK + 8, b'\1\0')
        self.words(SINK + 12, 1, 1)

    def hook(self, uc, address, size, data):
        if address == 0x15c402:
            p = [uc.reg_read(r) for r in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2)]
            self.sent.append(dict(aspect=struct.unpack('<d', uc.mem_read(p[0],8))[0],
                                  dimensions=list(struct.unpack('<HH', uc.mem_read(p[1],4))),
                                  selection=uc.mem_read(p[2],1)[0]))
            uc.reg_write(UC_ARM_REG_R0, 1)
        elif address == 0x191178:
            event=uc.reg_read(UC_ARM_REG_R1)
            assert event == 0x2bc
            self.published.append(uc.mem_read(uc.reg_read(UC_ARM_REG_R0),1)[0])
        elif address not in (0x2de392, 0x3a8580, 0x3a8698):
            return super().hook(uc,address,size,data)
        self.intercepts[hex(address)] += 1
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

    def state(self):
        return dict(expected_plane=self.u.mem_read(APP,1)[0], requested=self.word(SINK+12),
                    completed=self.word(SINK+16), pending=self.u.mem_read(SINK+9,1)[0])


def verify(path):
    code=path.read_bytes()
    if hashlib.sha256(code).hexdigest()!=SHA:raise ValueError('Requires exact008 image')
    rows=[]
    # Replace all sink fixture bytes, then execute its real constructor.
    # APP's seeded plane is not part of this constructor/connection assertion.
    n=SinkReplay(code)
    n.u.mem_write(SINK, bytes([0xa5])*20)
    assert n.call(0x1a7bcd,SINK)[0]==SINK
    constructed={k:v for k,v in n.state().items() if k!='expected_plane'}
    assert constructed==dict(requested=1,completed=2,pending=0)
    assert not n.sent and not n.published
    n.call(0x1a7d6f,SINK)
    assert n.sent==[dict(aspect=1.0,dimensions=[460,237],selection=1)]
    assert n.published==[2]
    connected={k:v for k,v in n.state().items() if k!='expected_plane'}
    assert connected==dict(requested=1,completed=1,pending=0)
    rows.append(dict(case='native_constructor_then_connection',constructed=constructed,
                     connected=connected,requests=list(n.sent),
                     local_completed_values=list(n.published),intercepts=dict(n.intercepts),
                     scope='Fresh sink object constructed natively; no destination callback or navigation state seeded into sink. Connection sender acceptance is intercepted as success; not a live external handshake.'))
    # Execute native registration/publication/dispatch, rather than calling the
    # destination callback directly. Publication here is an internal fixture.
    for registered in (False, True):
        for payload in (0, 1, 2, 255):
            n=SinkReplay(code)
            n.u.mem_map(0x2300000,0x100000)
            if registered:
                n.call(0x2b7e91)
            before=n.state()
            n.u.mem_write(INPUT,bytes((payload,)))
            n.call(0x1910f1,INPUT,0x1ee,1)
            assert not n.sent and n.state()==before
            n.call(0x1aa16f)
            expected=[dict(aspect=1.0,dimensions=[277,160],selection=0)] if registered and payload==1 else []
            assert n.sent==expected
            if expected:
                assert n.state()==dict(expected_plane=1,requested=0,completed=1,pending=1)
            else:
                assert n.state()==before
            rows.append(dict(case='registered_publication_dispatch',registered=registered,
                             payload=payload,requests=n.sent,final=n.state(),
                             intercepts=dict(n.intercepts),external_trigger_proved=False))
    for acknowledged,status in [(0,0),(1,0),(0,1)]:
        n=SinkReplay(code)
        before=n.state()
        n.call(0x1a7ce9,SINK,acknowledged,status)
        assert n.state()==before and not n.sent and not n.published
        rows.append(dict(case='unsolicited_completion',selection=acknowledged,status=status,unchanged=True))
    for payload in (0,1,2,255):
        n=SinkReplay(code)
        n.u.mem_write(INPUT,bytes((payload,)))
        n.call(0x2b7ecd,0x1ee,INPUT)
        if payload!=1:
            assert not n.sent and n.state()==dict(expected_plane=2,requested=1,completed=1,pending=0)
            rows.append(dict(case='destination_event',payload=payload,request_sent=False))
            continue
        assert n.sent==[dict(aspect=1.0,dimensions=[277,160],selection=0)]
        assert n.state()==dict(expected_plane=1,requested=0,completed=1,pending=1)
        for selection,status in [(1,0),(0,1)]:
            before=n.state()
            n.call(0x1a7ce9,SINK,selection,status)
            assert n.state()==before and not n.published
        n.call(0x1a7ce9,SINK,0,0)
        assert n.state()==dict(expected_plane=1,requested=0,completed=0,pending=0)
        assert n.published==[1]
        # Return through the same local policy boundary, then acknowledge cluster.
        n.u.mem_write(INPUT,b'\2')
        n.call(0x2b7ecd,0x1ee,INPUT)
        assert n.sent[-1]==dict(aspect=1.0,dimensions=[460,237],selection=1)
        n.call(0x1a7ce9,SINK,1,0)
        assert n.state()==dict(expected_plane=2,requested=1,completed=1,pending=0)
        assert n.published==[1,2]
        rows.append(dict(case='HUD_request_and_return',payload=payload,requests=n.sent,
                         local_completed_values=n.published,wrong_completion_rejected=True,
                         failed_completion_rejected=True,final=n.state(),intercepts=dict(n.intercepts)))
    return dict(passed=True,image_sha256=SHA,cases=rows,car_ready=False,
                limits='Synthetic connected objects and local destination event. Native registration, event copy, dispatch, sink constructor, connection handler, callback, actual vtable/thunk, request sender and completion validation execute. Transport sender, local event delivery, mutex and logging are intercepted. No external trigger of local destination event is proved. The local return is not an external cleanup command. No image binding, physical rendering, warning coexistence or car execution.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.write_text(json.dumps(verify(a.image),indent=2)+'\n')
    print('PASS: native HUD request/acknowledgment/return; unsolicited completion cannot select HUD.')
