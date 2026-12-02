"""Emulator-only factory-popup coexistence experiment using captured B00E requests.

Call exercise(ctx) from the bounded local runner after standalone refresh proof.
Uses only a loopback port from this emulator's ports.json. No debugger or memory
writes. A mismatch is a result, not a reason to replace the observed capture.
"""
import json
import os
import socket
import struct
import time
from pathlib import Path
from PIL import Image
import numpy as np
from expected import decode_frame, expected_frame

START = bytes.fromhex('3101a1025c000000')
STOP = bytes.fromhex('3102a102')


def exercise(ctx):
    root, work, out = (Path(ctx[k]) for k in ('root', 'work', 'out'))
    exchange, shot = ctx['exchange'], ctx['shot']
    fixtures = root / 'outputs/hud-table-selection-trace-2026-11-30'
    port = json.loads((work / 'supra-mid/run/ports.json').read_text())['someip']['tcp']['30502']
    wire = socket.create_connection(('127.0.0.1', port), timeout=5)
    wire.settimeout(5)
    events=[]; comparisons=[]; errors=[]; seq=0
    cooperative=os.environ.get('AUTONATIVE_COOPERATIVE_HANDOFF')=='1'
    def event(name):
        events.append(dict(event=name, scenario='factory-popup', monotonic=time.monotonic()))
    def recv(n):
        data=b''
        while len(data)<n:
            part=wire.recv(n-len(data))
            if not part:raise RuntimeError('Local emulator connection closed')
            data+=part
        return data
    def replay(n):
        nonlocal seq
        original=(fixtures/f'full-image-wire-{n:02d}-request.bin').read_bytes()
        method=struct.unpack_from('>H',original,2)[0]; body=original[16:];seq+=1
        request=struct.pack('>HHIHHBBBB',0xb00e,method,len(body)+8,0x5348,seq,1,1,0,0)+body
        (out/f'coexist-{seq:03d}-request.bin').write_bytes(request);wire.sendall(request)
        for _ in range(20):
            header=recv(16);svc,m,l,c,s,p,i,k,rc=struct.unpack('>HHIHHBBBB',header)
            if not 8<=l<=65544:raise ValueError('Invalid reply length')
            response=recv(l-8)
            if svc==0xffff or s!=seq:continue
            if (svc,m,c,p,i,k,rc)!=(0xb00e,method,0x5348,1,1,128,0):raise ValueError('Reply identity mismatch')
            (out/f'coexist-{seq:03d}-response.bin').write_bytes(header+response)
            return response
        raise RuntimeError('No matched B00E reply')
    def withdraw():
        for n in (11,12,13,14):replay(n)
    def popup():
        for n in (6,7,8,9):replay(n)
        replay(4)
    def rgb(name):return np.asarray(Image.open(out/name).convert('RGB'))
    try:
        exchange(STOP);time.sleep(3);shot('coexist-baseline');event('baseline')
        for n in range(1,10):replay(n)
        replay(4);time.sleep(3);shot('coexist-factory-control');event('factory_control')
        withdraw();time.sleep(3)
        exchange(START);time.sleep(4);shot('coexist-custom-before');event('custom_started')
        if cooperative:
            exchange(STOP);time.sleep(3);event('controller_withdrew_custom')
        popup();time.sleep(3);shot('coexist-factory-active');event('factory_requested')
        for d in ('hud','cluster'):
            a=f'coexist-factory-active-{d}.png';b=f'coexist-factory-control-{d}.png'
            comparisons.append(dict(label=f'factory-{d}',actual=a,expected=b,changed_pixels=int(np.any(rgb(a)!=rgb(b),axis=2).sum())))
        withdraw();event('factory_withdrawn')
        if cooperative:
            exchange(START);event('controller_restarted_custom')
        time.sleep(4);shot('coexist-custom-resumed')
        crop=Image.open(out/'coexist-custom-resumed-hud.png').convert('RGB').crop((36,54,444,186))
        frame=decode_frame(crop);expected_frame(frame).save(out/'coexist-resumed-expected.png');crop.save(out/'coexist-resumed-actual.png')
        comparisons.append(dict(label='custom-resumed',actual='coexist-resumed-actual.png',expected='coexist-resumed-expected.png',changed_pixels=int(np.any(np.asarray(crop)!=np.asarray(expected_frame(frame).convert('RGB')),axis=2).sum())))
        event('custom_resumed')
    except Exception as exc:
        errors.append(repr(exc));raise
    finally:
        try:withdraw()
        except Exception as exc:errors.append('withdraw: '+repr(exc))
        try:exchange(STOP)
        except Exception as exc:errors.append('STOP: '+repr(exc))
        wire.close();time.sleep(4);shot('coexist-cleared');event('stopped')
        (out/'factory-coexistence.json').write_text(json.dumps(dict(events=events,comparisons=comparisons,errors=errors,cooperative_controller=cooperative,scope='Factory popup only; cooperative mode explicitly sends STOP before factory request and START after withdrawal. Does not establish autonomous receiver arbitration or every warning/navigation path.'),indent=2)+'\n')
