"""Replay the retained control sequence and supply pictures through HMIEmu's video file."""
from pathlib import Path
import json
import hashlib
import math
import struct
import time
from PIL import Image, ImageOps
from hmiemu.ports.someip_gw import OWN_IP, SD_PORT
from hmiemu.ports.display_sink import subscribe_message, complete_message
from hmiemu.ports.pip_picture import frame


class Inbox:
    def __init__(self):
        self.data = bytearray()
    def sendall(self, piece):
        self.data.extend(piece)
    def close(self):
        pass
    def take(self):
        if len(self.data) < 8:
            return None
        size = 8 + struct.unpack_from(">I", self.data, 4)[0]
        if not 16 <= size <= 100000:
            raise ValueError(f"Bad SOME/IP length {size}")
        if len(self.data) < size:
            return None
        packet = bytes(self.data[:size])
        del self.data[:size]
        return packet


def exercise(project, run, station, pump, input_dir, set_test_speed=None, record_display_registers=False, set_test_rpm=None):
    source = project / "outputs/hud-video-header-destination-2026-12-01/normal"
    markers, responses, events = {}, [], []
    register_marks = {}
    def mark(name):
        if record_display_registers:
            register_marks[name] = (run / "q_log.txt").stat().st_size
            (run / "register-markers.json").write_text(json.dumps(register_marks, indent=2))
        markers[name] = (run / "gt.gpu3d").stat().st_size
        (run / "markers.json").write_text(json.dumps(markers, indent=2))
        print(name, markers[name], flush=True)
    def connect(port, local):
        inbox = Inbox()
        flow = dict(sock=inbox,cport=port,pc=local,lport=local,state="syn",seq=0x1000,ack=0,out=b"")
        station.flows[inbox] = flow
        station.flow_by_pc[local] = flow
        station.flow_by_lport[local] = flow
        station._tcp_send(flow,2)
        timeout = time.monotonic() + 7
        while time.monotonic() < timeout and flow["state"] == "syn":
            pump(.02)
        if flow["state"] != "open":
            raise RuntimeError(f"Guest connection {port} is {flow['state']}")
        return flow
    guide, sink = connect(30502,41000), connect(30503,41001)
    def subscribe(sequence, cancel=False):
        packet = bytearray(subscribe_message(41001, sequence))
        packet[48:52] = OWN_IP
        if cancel:
            packet[33:36] = bytes(3)
        station._send_udp(SD_PORT, SD_PORT, packet)
    def poll(seconds):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            pump(.02)
            while (packet := sink["sock"].take()) is not None:
                if packet[:4] == bytes.fromhex("b0098001"):
                    scale,w,h,sel = struct.unpack_from(">dHHB",packet,16)
                    events.append(dict(scale=scale,width=w,height=h,selection=sel,hex=packet.hex()))
                    station._tcp_data(sink, complete_message(sel))
                    print("selection", events[-1], flush=True)
    def request(index):
        prefix = f"sink-watch-video-wire-{index:02d}"
        req = (source / (prefix + "-request.bin")).read_bytes()
        reference = (source / (prefix + "-response.bin")).read_bytes()
        station._tcp_data(guide, req)
        until = time.monotonic() + 8
        while time.monotonic() < until:
            poll(.02)
            while (ans := guide["sock"].take()) is not None:
                if ans[:4] == req[:4] and ans[8:12] == req[8:12]:
                    if ans[14:16] != bytes.fromhex("8000"):
                        raise RuntimeError(f"Receiver rejected request {index}: {ans.hex()}")
                    if index in (3,5,34) and ans[16:] != reference[16:]:
                        raise RuntimeError(f"Resource presence mismatch {index}")
                    responses.append(dict(index=index,answer=ans.hex()))
                    return
        raise TimeoutError(f"Guest response {index}")
    seq = 1
    subscribe(seq)
    for i in range(1,6): request(i)
    poll(3)
    mark("baseline")
    for i in range(6,20): request(i)
    poll(2)
    if not events or (events[-1]["width"],events[-1]["height"],events[-1]["selection"]) != (460,237,1):
        raise RuntimeError(f"Receiver selection unavailable: {events}")
    n = 0
    frame_log = []
    def send_frame(im, source):
        nonlocal n
        n += 1
        raw = frame(im, n, 1)
        write = run / "video.tmp"
        write.write_bytes(raw)
        write.replace(run / "video.raw")
        frame_log.append(dict(n=n, source=source, time=time.monotonic(),
                              video_sha256=hashlib.sha256(raw).hexdigest()))
    def hold(im, label, source):
        nonlocal seq
        seq += 1
        subscribe(seq)
        for _ in range(13):
            send_frame(im, source)
            poll(.24)
        mark(label)
    def load(p):
        with Image.open(p) as im:
            return ImageOps.contain(im.convert("RGBA"), (460, 237))
    manifest = input_dir / "motion.json"
    if manifest.is_file():
        motion = json.loads(manifest.read_text())
        fps = float(motion["fps"])
        files = [input_dir / name for name in motion["frames"]]
        if not (math.isfinite(fps) and fps > 0 and len(files) >= 2):
            raise ValueError("Motion manifest requires a positive frame rate and at least two pictures")
        prepared = [load(p) for p in files]
        hold(prepared[0], "motion-first", files[0].name)
        if set_test_speed:
            set_test_speed(30)
            hold(prepared[0], "redraw-speed-30", files[0].name)
        if set_test_rpm:
            set_test_rpm(3500)
            hold(prepared[0], "redraw-rpm-3500", files[0].name)
        start = time.monotonic()
        for index, (p, im) in enumerate(zip(files, prepared)):
            send_frame(im, p.name)
            due = start + (index+1)/fps
            poll(max(.001, due - time.monotonic()))
            mark(f"motion-{index:04d}")
            if index and index % max(1, round(fps * 8)) == 0:
                seq += 1
                subscribe(seq)
        hold(prepared[-1], "motion-last", files[-1].name)
        if set_test_speed:
            set_test_speed(0)
            hold(prepared[-1], "redraw-speed-0", files[-1].name)
        if set_test_rpm:
            set_test_rpm(0)
            hold(prepared[-1], "redraw-rpm-0", files[-1].name)
    else:
        if set_test_speed or set_test_rpm:
            raise ValueError("Redraw controls require a motion manifest")
        files = sorted(input_dir.glob("*.png"))
        if not files:
            raise RuntimeError("No image frames supplied")
        for i,p in enumerate(files):
            hold(load(p), f"frame-{i:03d}-{p.stem}", p.name)
    hold(Image.new("RGBA", (460,237)), "transparent", "transparent")
    (run/"video-frames.json").write_text(json.dumps(frame_log, indent=2))
    for i in range(26,35): request(i)
    subscribe(seq+1, True)
    poll(6)
    mark("cleared")
    (run/"session.json").write_text(json.dumps(dict(events=events,responses=responses,input_files=[p.name for p in files],frames=n),indent=2))
