"""Boot the existing paired receiver on local files and an anonymous UNIX socketpair."""
import argparse
import os
from pathlib import Path
import select
import socket
import subprocess
import sys
import time
from types import SimpleNamespace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--inputs", type=Path, help="Directory containing source frames or motion.json")
    parser.add_argument("--wait-for-motion", type=float, default=0, metavar="SECONDS",
                        help="Keep the cluster awake while waiting for input/motion.json")
    parser.add_argument("--hud-redraw-control", action="store_true",
                        help="Change the simulated speed during a held map to exercise both displays")
    parser.add_argument("--tach-redraw-control", action="store_true",
                        help="Raise and lower simulated engine speed during a held map")
    parser.add_argument("--record-display-registers", action="store_true",
                        help="Enable graphics-board logging and save its byte offset at each test stage")
    args = parser.parse_args()
    root = args.project.resolve()
    run = args.run_dir.resolve()
    run.mkdir(parents=True, exist_ok=False)
    reference = root / "work/hmiemu-reference"
    system = root / "outputs/hud-full-emulator-008"
    sys.path.insert(0, str(reference))
    for key in ("HMIEMU_DEV_KPATCH", "HMIEMU_DEV_GPATCH", "HMIEMU_DEV_GDB", "HMIEMU_DEV_KGDB"):
        os.environ.pop(key, None)
    os.environ["HMIEMU_DEV_BOARDLOG"] = "0"
    from hmiemu.families.supra_mid import recipe
    from hmiemu.probe import load_controls, plan, Message
    from hmiemu.ports import someip_gw

    qemu = system / "tools/qemu-11.1.3/build-x86/qemu-system-arm"
    state = run / "state"
    state.mkdir()
    for name in ("nand.img", "eep.bin"):
        subprocess.run(["cp", "-c", str(system / "supra-mid/state" / name), str(state / name)], check=True)
    fixture = SimpleNamespace(dir=str(system / "supra-mid"), state=str(state), rd=str(run),
                              video_file=str(run / "video.raw"), net=None, qemu=str(qemu))
    for name in ("link.in", "can.in"):
        (run / name).touch()
    for name in ("link.kw", "link.gw"):
        os.mkfifo(run / name)
    host, guest = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
    host.setblocking(False)
    class DeviceCable:
        def sendto(self, packet, _unused):
            return host.send(packet)
    class Station(someip_gw.Gateway):
        def __init__(self):
            self.eth = DeviceCable()
            self.qemu_port = 1
            self.cluster_mac = None
            self.ident = 1
            self.flows = {}
            self.flow_by_pc = {}
            self.flow_by_lport = {}
            self.client_of = {}
            self.sd_clients = []
            self.ev = None
            self.sd_messages = []
        def _rewrite_sd(self, data, inbound, client=None):
            if inbound:
                self.sd_messages.append(data)
            return data
    station = Station()
    controls = load_controls("supra-mid")
    ignition, error = plan(controls, "ignition", ["on"])
    assert not error
    feeders = [[Message(controls, m, v), int(m["id"],16), m.get("cycle_ms",100)/1000, 0] for m,v in ignition]
    def set_control(name, value):
        messages, error = plan(controls, name, [str(value)])
        if error:
            raise ValueError(error)
        for definition, values in messages:
            message_id = int(definition["id"], 16)
            message = Message(controls, definition, values)
            for feed in feeders:
                if feed[1] == message_id:
                    message.n = feed[0].n
                    feed[0] = message
                    break
            else:
                feeders.append([message, message_id, definition.get("cycle_ms", 100)/1000, 0])
    children = []
    def launch(name, argv, env, fds=()):
        log = (run / f"{name}.log").open("wb")
        clean = {k:v for k,v in os.environ.items() if not k.startswith("HMIEMU_DEV_")}
        child = subprocess.Popen(argv, cwd=run, env={**clean, **env}, stdout=log, stderr=log, pass_fds=fds)
        log.close()
        children.append(child)
    trace = run / "gt.gpu3d"
    started = time.monotonic()
    cable_count = [0]
    def pump(seconds):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            now = time.monotonic()
            with (run / "can.in").open("a") as f:
                for feed in feeders:
                    if now >= feed[3]:
                        f.write(f"{feed[1]:x} {feed[0].next().hex()}\n")
                        feed[3] = now + feed[2]
            if select.select([host], [], [], .01)[0]:
                try:
                    while True:
                        station._from_cluster(host.recv(65536))
                        cable_count[0] += 1
                except BlockingIOError:
                    pass
            for child in children:
                if child.poll() is not None:
                    raise RuntimeError(f"Emulator child {child.pid} exited {child.returncode}")
    try:
        launch("kss", recipe.kss_argv(fixture) + ["-nic","none"], recipe.kss_env(fixture))
        pump(4)
        graphics_env = recipe.gss_env(fixture)
        if args.record_display_registers:
            graphics_env["MINIDIG_LOG"] = "1"
        launch("gss", recipe.gss_argv(fixture) + ["-nic",f"socket,fd={guest.fileno()}"], graphics_env, (guest.fileno(),))
        guest.close()
        while time.monotonic()-started < 60:
            pump(2)
            print(round(time.monotonic()-started), "s", cable_count[0], "frames", trace.stat().st_size if trace.exists() else 0, "GPU bytes", flush=True)
        inputs = args.inputs.resolve() if args.inputs else run.parent / "input"
        if args.wait_for_motion:
            manifest = inputs / "motion.json"
            deadline = time.monotonic() + args.wait_for_motion
            while not manifest.is_file() and time.monotonic() < deadline:
                pump(.25)
            if not manifest.is_file():
                raise TimeoutError(f"Waiting for motion input {manifest}")
        from file_session import exercise
        exercise(root, run, station, pump, inputs,
                 set_test_speed=(lambda v: set_control("speed", v)) if args.hud_redraw_control else None,
                 set_test_rpm=(lambda v: set_control("rpm", v)) if args.tach_redraw_control else None,
                 record_display_registers=args.record_display_registers)
    finally:
        for p in children:
            if p.poll() is None: p.terminate()
        for p in children:
            try: p.wait(timeout=6)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        host.close()
        guest.close()
        print("stopped", [p.returncode for p in children], flush=True)


if __name__ == "__main__":
    main()
