#!/usr/bin/env python3
"""Bounded actual-worker appearance test with explicitly synthetic loopback peers.

The generated SHP1 file has zero payloads except mandatory structural fields.
It is not a vehicle profile and demonstrates no native or receiver admission.
The worker must be a SUPRA_TEST/SUPRA_V22/SUPRA_FACTORY_RPM host build.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import socket
import struct
import subprocess
import tempfile
import time

from v22_integration import V22Server

STYLES = ('Basic', 'Orbit', 'Converge')
COLORS = ('Cyan', 'White', 'Green', 'Amber', 'Blue', 'Purple')
# Independent expected palette, not loaded from or drawn by the C++ renderer.
PALETTE = ((90,210,255),(240,245,250),(80,230,140),
           (255,190,55),(80,145,255),(190,115,255))
PIXELS = 230 * 36


def synthetic_profile(path):
    methods = (9,10,10,11,14,10,12,4,9,9,9,9,12,11,4,14,9)
    types = (33,34,29,10,40,15,32,0,33,17,33,33,32,10,0,40,17)
    ids = (0x21000000,0x22000004,0x1d00001d,0x0a000004,0x27000004,
           0x0f000004,0x20000000,0,0x21000000,0x11000000,0x21000000,
           0x21000000,0x20000000,0x0a000004,0,0x27000004,0x11000000)
    result = bytearray(b'SHP1' + struct.pack('>HH',10,7))
    for i,(method,kind,rid) in enumerate(zip(methods,types,ids)):
        length = {4:38,5:62,8:59,10:59,11:59}.get(i,17 if kind else 4)
        body = bytearray(length)
        struct.pack_into('>I',body,0,200)
        if kind:
            struct.pack_into('>I',body,4,rid)
            body[8] = kind
            struct.pack_into('>I',body,9,length-17)
        if i==4:
            struct.pack_into('>I',body,32,0x01000009)
        if i in (8,10,11):
            body[30] = {8:2,10:5,11:0}[i]
        result.extend(struct.pack('>HI',method,len(body)))
        result.extend(body)
    path.write_bytes(result)
    return hashlib.sha256(result).hexdigest()


def atomic_setting(path, value):
    temporary = path.with_name(path.name+'.test-new')
    fd = os.open(temporary,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:
        assert os.write(fd,value)==len(value)
        os.fsync(fd)
    finally:
        os.close(fd)
    temporary.replace(path)


def region_palette_counts(raw, rectangle):
    x0,y0,x1,y1 = rectangle
    counts = [0]*len(PALETTE)
    for y in range(y0,y1):
        for x in range(x0,x1):
            index = 4*(y*230+x)
            rgb = tuple(raw[index:index+3])
            if rgb in PALETTE:
                counts[PALETTE.index(rgb)] += 1
    return counts


def appearance(raw):
    assert len(raw)==PIXELS*4
    assert all(alpha==255 for alpha in raw[3::4])
    # decode_bgra reverses RLE tuples; the production red/blue correction means
    # its returned channels here are R,G,B,A relative to canonical source RGB.
    # Choose disjoint identifying areas in priority order, never text shapes.
    regions = ((0,(40,0,100,10)),(2,(40,30,80,35)),(1,(1,0,36,35)))
    for style,rectangle in regions:
        counts = region_palette_counts(raw,rectangle)
        matches = [color for color,count in enumerate(counts) if count>=3]
        if matches:
            assert len(matches)==1, (style,counts)
            return style,matches[0]
    raise AssertionError('No independent tach-region/palette match')


class AppearanceServer(V22Server):
    def ric(self, connection):
        connection.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        return super().ric(connection)

    def rpm(self, connection):
        connection.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        return super().rpm(connection)


def wait_for(server, process, wanted, start, budget_end, timeout=1.5):
    deadline = min(time.monotonic()+timeout,budget_end)
    cursor = start
    while time.monotonic()<deadline:
        while cursor<len(server.images):
            raw = server.images[cursor]
            if appearance(raw)==wanted:
                return cursor,raw
            cursor += 1
        assert process.poll() is None, 'Worker exited before requested appearance'
        assert not server.errors, server.errors
        time.sleep(.01)
    observed = [appearance(raw) for raw in server.images[start:]]
    raise AssertionError(('Timed out waiting for appearance',wanted,observed))


def start_worker(worker, profile, root, number):
    server = AppearanceServer('gears',root)
    server.start()
    env = {key:value for key,value in os.environ.items() if not key.startswith('SUPRA_')}
    env.update(SUPRA_V22_DASHBOARD_STYLE_FILE=str(root/'dashboard-style'),
               SUPRA_V22_TACH_COLOR_FILE=str(root/'tach-color'),
               SUPRA_V22_SHIFT_RPM_FILE=str(root/'shift-rpm'),
               SUPRA_V22_SHIFT_ENABLED_FILE=str(root/'shift-enabled'),
               SUPRA_V2_SHIFT_MODE='steady',
               SUPRA_V2_BOOST_ERRORS=str(root/f'boost-{number}.jsonl'))
    command = [str(worker),'--parked-v2-wide-combined-candidate',str(profile),
               '127.0.0.1','127.0.0.1','127.0.0.1','test-only','8',str(root/f'journal-{number}')]
    try:
        process = subprocess.Popen(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    except BaseException:
        server.close()
        raise
    return server,process


def finish_worker(server, process, output, number):
    if process.poll() is None:
        process.send_signal(signal.SIGTERM)
    stdout,stderr = process.communicate(timeout=3)
    (output/f'worker-{number}.stdout').write_text(stdout)
    (output/f'worker-{number}.stderr').write_text(stderr)
    result = json.loads(stdout)
    assert process.returncode==0, (result,stderr)
    assert result['cleanup_verified'] and not server.resources and not server.errors, (result,server.resources,server.errors)
    uploads = [body for method,body in server.requests if method==3]
    assert uploads and len(uploads)==len(server.images)
    assert all(struct.unpack_from('>HH',body,22)==(230,36) for body in uploads)
    encoded_sizes = [struct.unpack_from('>I',body,26)[0] for body in uploads]
    assert all(size<65500 for size in encoded_sizes)
    server.close()
    return dict(worker_report=result,uploads=len(uploads),
                max_encoded_bytes=max(encoded_sizes),resources_after_exit=len(server.resources),
                fixture_errors=server.errors)


def run(worker, output):
    started = time.monotonic()
    budget_end = started+10
    output.mkdir(parents=True,exist_ok=False)
    report = dict(scope='Actual host worker through loopback socket peers and decoded RLE uploads',
                  native_receiver_admission=False,native_hmi_test=False,vehicle_io=False,
                  profile='ZEROED SYNTHETIC STRUCTURAL SHP1 FIXTURE; never a native vehicle profile',
                  loopback_addresses=['127.0.0.1'],test_only_monitor=True,
                  factory_rpm_stub=6500,shift_threshold=7000,shift_enabled=False,observations=[])
    with tempfile.TemporaryDirectory(prefix='supra-appearance-loopback-') as temporary:
        root = Path(temporary)
        profile = root/'SYNTHETIC-LOOPBACK-ONLY.shp'
        report['synthetic_profile_sha256'] = synthetic_profile(profile)
        atomic_setting(root/'shift-rpm',b'7000\n')
        atomic_setting(root/'shift-enabled',b'off\n')
        server = process = None
        try:
            server,process = start_worker(worker,profile,root,1)
            initial_index,initial = wait_for(server,process,(0,0),0,budget_end)
            report['missing_preferences_default'] = 'Basic/Cyan'
            def record(style,color,index,raw):
                name=f'{style}-{STYLES[style].lower()}-{color}-{COLORS[color].lower()}.rgba'
                (output/name).write_bytes(raw)
                report['observations'].append(dict(style=STYLES[style],color=COLORS[color],
                    upload_index=index,decoded_rgba_sha256=hashlib.sha256(raw).hexdigest(),file=name))
            record(0,0,initial_index,initial)
            for style in range(3):
                for color in range(6):
                    if style==0 and color==0:
                        continue
                    index=len(server.images)
                    atomic_setting(root/'dashboard-style',f'{style}\n'.encode())
                    atomic_setting(root/'tach-color',f'{color}\n'.encode())
                    observed,raw=wait_for(server,process,(style,color),index,budget_end)
                    record(style,color,observed,raw)
            assert len(report['observations'])==18
            index=len(server.images)
            atomic_setting(root/'dashboard-style',b'9\n')
            atomic_setting(root/'tach-color',b'invalid\n')
            wait_for(server,process,(2,5),index,budget_end)
            # Require a full refresh window of post-write uploads to retain the
            # last accepted view/color, not merely one frame already in flight.
            deadline=min(time.monotonic()+.55,budget_end)
            while time.monotonic()<deadline:
                assert process.poll() is None
                time.sleep(.01)
            invalid_observations=[appearance(raw) for raw in server.images[index:]]
            assert invalid_observations and all(value==(2,5) for value in invalid_observations)
            report['invalid_preferences_retain_last'] = dict(style='Converge',color='Purple',observed_uploads=len(invalid_observations))
            index=len(server.images)
            atomic_setting(root/'dashboard-style',b'1\n')
            atomic_setting(root/'tach-color',b'2\n')
            wait_for(server,process,(1,2),index,budget_end)
            report['first_run'] = finish_worker(server,process,output,1)
            server=process=None
            server,process = start_worker(worker,profile,root,2)
            restart_index,restart_image = wait_for(server,process,(1,2),0,budget_end)
            assert restart_index==0, 'The first restart upload must use saved choices'
            report['restart_saved_choice'] = dict(style='Orbit',color='Green',first_upload_matches=True,
                                                  decoded_rgba_sha256=hashlib.sha256(restart_image).hexdigest())
            report['second_run'] = finish_worker(server,process,output,2)
            server=process=None
        except BaseException as error:
            report['passed']=False
            report['failure']=repr(error)
            report['duration_seconds']=round(time.monotonic()-started,3)
            (output/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
            raise
        finally:
            if process is not None:
                if process.poll() is None:
                    process.send_signal(signal.SIGTERM)
                try:
                    stdout,stderr=process.communicate(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill();stdout,stderr=process.communicate(timeout=2)
                (output/'failed-worker.stdout').write_text(stdout)
                (output/'failed-worker.stderr').write_text(stderr)
            if server is not None:
                server.close()
            for path in root.glob('journal-*'):
                if path.is_file():
                    (output/path.name).write_bytes(path.read_bytes())
    report['duration_seconds']=round(time.monotonic()-started,3)
    report['passed']=True
    (output/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('worker',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.worker.resolve(),args.output.resolve())
