#!/usr/bin/env python3
"""Bounded offline test of stock Guidance road bitmap plus cluster PiP.

Connects only to an identified local HMIEmu process. Uses existing codecs and
the retained private profile; no receiver code changes or internal calls.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import shutil
import socket
import struct
import sys
import time

from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--workspace', type=Path, required=True)
p.add_argument('--lab', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--tach-inputs', type=Path, required=True)
p.add_argument('--baseline-dir', type=Path, required=True)
p.add_argument('--native-headers', type=Path)
p.add_argument('--dashboard-inputs', type=Path)
p.add_argument('--boundary-probe', action='store_true')
p.add_argument('--endurance-seconds',type=int,default=0)
p.add_argument('--source-size',default='277x160',choices=['277x160','460x237'])
p.add_argument('--video-hz',type=int,default=5,choices=[5,10,20])
p.add_argument('--extended', action='store_true', help='Add producer interruption and interleaved updates')
a = p.parse_args()
assert 0<=a.endurance_seconds<=600
source_size=tuple(map(int,a.source_size.split('x')))
root, lab, out = a.workspace.resolve(), a.lab.resolve(), a.output.resolve()
out.mkdir(parents=True, exist_ok=False)
sys.path[:0] = [str(root/'work/hmiemu-reference'), str(Path(__file__).resolve().parents[1])]
from hmiemu.ports.someip_gate import ric_string
from hmiemu.ports.display_sink import DisplaySink, subscribe_message
from hmiemu.ports.pip_picture import frame, pieces
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra, swap_red_blue
from ric_graph import decode_graph_body, encode_description_body
from run_corrected_pip_trial import plan
from pip_trial import descriptor, detail, state, withdrawal
from b006_distance import replace_distance

runtime = lab/'supra-mid'
ports = json.loads((runtime/'run/ports.json').read_text())
import subprocess
owner = subprocess.check_output(['ps','-p',str(ports['pid']),'-o','command='], text=True)
assert '-m hmiemu run supra-mid' in owner and str(lab) in owner, owner
assert json.loads((lab/'identity.json').read_text())['hmiemu_revision'] == '4323d0bd9c0cc57b5239618a5ed2f24f325939c6'
profile_path = root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin'
profile = profile_path.read_bytes()
assert hashlib.sha256(profile).hexdigest() == 'f621e800338a3225f9fecf20f98b6938034aafb4f6bebb208e1ea156b89f4791'
setup_n, clear_n = struct.unpack_from('>HH', profile, 4)
commands, at = [], 8
for _ in range(setup_n+clear_n):
    method, size = struct.unpack_from('>HI', profile, at); at += 6
    commands.append((method, profile[at:at+size])); at += size
assert at == len(profile)

# Independent full-frame readiness witness. Never adopt a transient factory menu
# as the clean baseline, and never issue drawing commands while it is present.
from PIL import ImageChops
ready_deadline=time.monotonic()+60
consecutive=0
while consecutive<6 and time.monotonic()<ready_deadline:
    equal=True
    for display in ('hud','cluster'):
        try:
            observed=Image.open(runtime/f'out/{display}.png').convert('RGB')
            expected=Image.open(a.baseline_dir/f'00-baseline-{display}.png').convert('RGB')
            equal=equal and observed.size==expected.size and ImageChops.difference(observed,expected).getbbox() is None
        except OSError: equal=False
    consecutive=consecutive+1 if equal else 0
    time.sleep(.5)
assert consecutive==6,'Factory baseline unavailable; no drawing authorized'
(out/'baseline-admission.json').write_text(json.dumps(dict(consecutive_full_frame_matches=consecutive,reference=str(a.baseline_dir),scope='Known synthetic emulator baseline only')))
sock = socket.create_connection(('127.0.0.1', ports['someip']['tcp']['30502']), timeout=8)
sock.settimeout(8); sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
sink = DisplaySink(ports['someip']['sd_port'], ports['someip']['tcp']['30503'])
video = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
seq, nframe = 0, 0
tx, stages, events, video_log, errors = [], [], [], [], []
selection, current_video, allocation = None, None, None
graph = False
owned = set()
current_tach = None
start = time.monotonic()

def save():
    (out/'session.json').write_text(json.dumps(dict(transactions=tx, stages=stages,
        sink_events=events, video_frames=video_log, errors=errors,
        scope='Stock 008 graphics application; external emulator graphics inputs; synthetic telemetry; no car access'), indent=2))

def read(n):
    b = b''
    while len(b) < n:
        chunk = sock.recv(n-len(b))
        if not chunk: raise RuntimeError('Receiver closed connection')
        b += chunk
    return b

def call(method, body, empty=True):
    global seq
    seq += 1
    request = struct.pack('>HHIHHBBBB', 0xb006, method, len(body)+8, 0x5348, seq, 1, 1, 0, 0)+body
    (out/f'wire-{seq:04d}-request.bin').write_bytes(request)
    sock.sendall(request)
    deadline = time.monotonic()+8
    while time.monotonic() < deadline:
        h = read(16); svc, meth, length, client, session, proto, interface, kind, rc = struct.unpack('>HHIHHBBBB', h)
        assert 8 <= length <= 65544
        b = read(length-8)
        if (svc,meth,client,session) != (0xb006,method,0x5348,seq): continue
        (out/f'wire-{seq:04d}-response.bin').write_bytes(h+b)
        tx.append(dict(seq=seq, method=method, return_code=rc, response=b.hex(), seconds=time.monotonic()-start))
        assert kind == 128 and rc == 0, tx[-1]
        if empty: assert b == b'', tx[-1]
        return h+b
    raise TimeoutError('Response not received')

def poll(seconds):
    global selection, nframe
    end, last = time.monotonic()+seconds, 0
    while time.monotonic() < end:
        now = time.monotonic(); sink.tick(now)
        for sk in select.select(sink.sockets(),[],[],.02)[0]:
            for ev in sink.on_readable(sk, now):
                events.append(ev)
                if ev[0] == 'request':
                    selection = ev[1:]; print('selection', selection, flush=True)
        if current_video is not None and selection and now-last >= 1./a.video_hz:
            assert tuple(selection[:3]) == (1,460,237), selection
            nframe += 1
            raw = frame(current_video, nframe, 1)
            if a.native_headers and native_mode:
                header = native_headers[(nframe % 65536)*84:(nframe % 65536+1)*84]
                raw = header + raw[84:]
            for i, datagram in enumerate(pieces(raw,nframe)):
                video.sendto(datagram,('127.0.0.1',ports['video']['port']))
                if i % 24 == 23: time.sleep(.002)
            video_log.append(dict(frame=nframe, image=hashlib.sha256(current_video.tobytes()).hexdigest(), seconds=now-start))
            last = now

def shot(label, seconds=4):
    poll(seconds)
    row = dict(label=label, seconds=time.monotonic()-start, tach=current_tach, selection=selection, video=None if current_video is None else hashlib.sha256(current_video.tobytes()).hexdigest())
    for display in ('hud','cluster'):
        for attempt in range(20):
            try:
                im = Image.open(runtime/f'out/{display}.png'); im.load(); break
            except OSError: time.sleep(.05)
        im.save(out/f'{label}-{display}.png')
        row[display+'_sha256'] = hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
    stages.append(row); save(); print('STAGE',label,flush=True)

def upload(index):
    global current_tach
    rid = (0x01000009,0x01000008)[len([t for t in tx if t['method']==14]) % 2]
    # A previous selected resource is not modified in place.
    if current_tach is not None: rid = 0x01000008 if current_tach['id']==0x01000009 else 0x01000009
    pixels = (a.tach_inputs/f'perf-{index:03d}.bgra').read_bytes()
    assert len(pixels)==230*36*4
    if rid in owned:
        call(8,struct.pack('>II',200,rid)); owned.remove(rid)
    assert call(2,struct.pack('>IIB',200,rid,1),False)[16:] == b'\0'
    owned.add(rid)
    call(3,encode_bitmap_body(200,rid,1,(230,36),encode_bgra(swap_red_blue(pixels))))
    method, body = commands[4]
    assert method==14 and body[32:36]==struct.pack('>I',0x01000009)
    call(method,body[:32]+struct.pack('>I',rid)+body[36:])
    current_tach = dict(index=index,id=rid,sha256=hashlib.sha256(pixels).hexdigest())

def description(road=True, pip=True):
    d = decode_graph_body(*commands[5])['description']
    d.pop('outer_identity_matches'); d.pop('model_id'); d.pop('model_type')
    d['coming_road_id'] = 0x27000004 if road else 0xffffffff
    d['detailed_maneuver_id'] = allocation['models'][7] if pip else 0x0a000004
    return encode_description_body(200,allocation['models'][15],15,**d)

def card(label, color):
    im=Image.new('RGBA',(460,237),(4,8,12,255)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,459,236),outline=color,width=6)
    for x,y in ((8,8),(436,8),(8,213),(436,213)): d.rectangle((x,y,x+15,y+15),fill=color)
    d.text((30,33),'CLUSTER '+label,font=ImageFont.load_default(size=34),fill=color)
    d.text((30,90),'OIL  105 C',font=ImageFont.load_default(size=27),fill='white')
    d.text((30,133),'BOOST  18 PSI',font=ImageFont.load_default(size=27),fill='white')
    d.text((30,181),'SIMULATED INPUT',font=ImageFont.load_default(size=18),fill=(150,160,170))
    im.save(out/f'input-cluster-{label}.png'); return im

native_mode=False
native_headers=a.native_headers.read_bytes() if a.native_headers else b''
if a.native_headers: assert len(native_headers)==65536*84
cards=[card('A',(0,220,255,255)),card('B',(255,70,180,255))]
def clear(label):
    global current_video
    current_video = None
    for m,b in commands[setup_n:]+withdrawal(allocation): call(m,b)
    shot(label,3)

def start_mode(mode,index=30):
    global graph,current_video
    graph=True
    if mode=='mirror':
        upload(index)
        for i,(m,b) in enumerate(commands[:setup_n]):
            if i!=4: call(m,b)
        current_video=None
    else:
        from pip_trial import steps
        if mode=='both': upload(index)
        for m,b in steps(allocation):
            # Exactly the known graph; combined variant adds the road reference.
            if m==10 and len(b)>8 and b[8]==15:
                b=description(road=mode=='both')
            call(m,b)
        current_video=cards[0]

try:
    create=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1),False)
    allocation=plan(create,profile,'day',69)
    if a.dashboard_inputs:allocation.update(width=source_size[0],height=source_size[1])
    call(4,struct.pack('>I',200)); shot('00-baseline')
    rid=allocation['resource_id']
    assert call(2,struct.pack('>IIB',200,rid,2),False)[16:]==b'\0'
    owned.add(rid);call(3,descriptor(allocation))
    if a.dashboard_inputs:
        assert a.native_headers
        native_mode=True;start_mode('both',30)
        dashboard_files=sorted(a.dashboard_inputs.glob('frame-*.bgra'))
        assert len(dashboard_files)>=10
        if a.endurance_seconds:dashboard_files=[dashboard_files[i%len(dashboard_files)] for i in range(a.endurance_seconds)]
        for idx,path in enumerate(dashboard_files):
            pixels=path.read_bytes();assert len(pixels)==source_size[0]*source_size[1]*4
            current_video=Image.frombytes('RGBA',source_size,pixels,'raw','BGRA')
            current_video.save(out/('input-'+path.stem+'.png'))
            shot('dashboard-%03d'%idx,1)
            if idx%4==3: upload(50 if idx%8==3 else 30)
        # Producer silence must not be mistaken for automatic frame expiry.
        current_video=None;shot('dashboard-source-silence',3)
        clear('dashboard-withdrawn')
    elif a.boundary_probe:
        assert a.native_headers
        start_mode('both',30);shot('01-convenience-positive')
        current_video=cards[1];native_mode=True;shot('02-native-header-B',6)
        native_mode=False;shot('03-convenience-B-positive',4)
        clear('04-boundary-clear')
        native_mode=True;start_mode('both',30);shot('05-native-first-A',6)
        current_video=cards[1];shot('06-native-first-B',6)
        clear('07-native-first-clear')
        native_mode=False;start_mode('both',30);shot('08-new-convenience-A')
        current_video=cards[1];shot('09-new-convenience-B')
        clear('10-new-convenience-clear')
    else:
        start_mode('cluster');shot('01-cluster-only-fresh')
        current_video=cards[1];shot('02-cluster-only-B')
        clear('03-clear-cluster')
        start_mode('mirror');shot('04-mirror')
        clear('05-clear-mirror')
        start_mode('both');shot('06-both')
        current_video=cards[1];shot('07-both-B')
        clear('08-clear-both')
        start_mode('mirror',30);shot('09-mirror-after-panel')
        clear('10-clear-mirror')
        start_mode('cluster');shot('11-cluster-after-mirror')
        clear('12-clear-cluster')
        start_mode('both',50);shot('13-both-return')
        # New independent-removal candidate: remove the owned PiP resource after
        # detaching its model, while preserving road bitmap and native validation.
        call(10,description(pip=False));call(11,withdrawal(allocation)[3][1]);call(4,struct.pack('>I',200))
        current_video=None
        call(8,struct.pack('>II',200,rid));owned.remove(rid)
        assert call(2,struct.pack('>IIB',200,rid,2),False)[16:]==b'\0'
        shot('14-panel-resource-removed-road-held')
        clear('15-clear-final')
        start_mode('mirror',50);shot('16-mirror-removal-control')
        clear('17-clear-control')
finally:
    current_video=Image.new('RGBA',(460,237))
    try: poll(.5)
    except Exception as e: errors.append('transparent: '+repr(e))
    if graph:
        for m,b in commands[setup_n:]+(withdrawal(allocation) if allocation else []):
            try: call(m,b)
            except Exception as e: errors.append('withdrawal: '+repr(e))
    for rid in sorted(owned):
        try:
            call(8,struct.pack('>II',200,rid))
            kind=2 if rid==allocation['resource_id'] else 1
            assert call(2,struct.pack('>IIB',200,rid,kind),False)[16:]==b'\0'
        except Exception as e: errors.append('resource cleanup: '+repr(e))
    try:
        if sink.tcp:
            msg=bytearray(subscribe_message(sink.tcp.getsockname()[1],sink._next()));msg[33:36]=bytes(3);sink._sd_send(bytes(msg))
        current_video=None; shot('99-final-clear',8)
    except Exception as e: errors.append('final capture: '+repr(e))
    save(); sink.close();video.close();sock.close()
assert not errors,errors
