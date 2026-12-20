#!/usr/bin/env python3
"""Restore retained exact-008 paired inputs; observe boot, never contact a car.

No debugger, guest call, source upload, or receiver application patch. Existing
emulator preparation accommodations are retained and identified by hashes.
This verifies availability of the runtime, not MOST admission or HUD rendering.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--seconds', type=int, default=120, choices=range(30, 301))
    a = p.parse_args()
    root, out = a.workspace.resolve(), a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = root / 'outputs/hud-full-emulator-008/supra-mid'
    baseline_path = root / 'outputs/v3-testbmp-runtime-h-2026-12-02/asset-substitution.json'
    pins = json.loads(baseline_path.read_text())['files']
    checked = []
    for name, hashes in pins.items():
        actual = sha(source / name)
        if actual != hashes['source']:
            raise ValueError('Retained original differs: ' + name)
        checked.append(dict(name=name, sha256=actual, bytes=(source/name).stat().st_size))
    gp = root / 'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
    assert sha(gp) == '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
    qemu = root / 'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'
    hmi = root / 'work/hmiemu-reference'
    version = subprocess.check_output([str(qemu), '--version'], text=True)
    machines = subprocess.check_output([str(qemu), '-machine', 'help'], text=True)
    assert 'minidig ' in machines and 'minikss ' in machines
    (out/'qemu-version.txt').write_text(version)
    (out/'qemu-machines.txt').write_text(machines)
    receipt = dict(classification='paired-emulator availability, not bitmap admission',
        prepared_inputs=checked, source_application_sha256=sha(gp),
        qemu=dict(path=str(qemu), sha256=sha(qemu)),
        hmiemu_commit=subprocess.check_output(['git','-C',str(hmi),'rev-parse','HEAD'],text=True).strip(),
        hmiemu_changes=subprocess.check_output(['git','-C',str(hmi),'status','--short'],text=True),
        argv=sys.argv, frames=[], errors=[])
    (out/'inputs.json').write_text(json.dumps(receipt, indent=2)+'\n')
    work = out/'work'
    shutil.copytree(source, work/'supra-mid', ignore=shutil.ignore_patterns('out','run'))
    sys.path.insert(0, str(hmi))
    from hmiemu.probe import load_controls, plan, Message
    from hmiemu.ports.endpoints import pack_can
    controls = load_controls('supra-mid')
    todo, error = plan(controls, 'ignition', ['on'])
    assert not error
    messages = [(Message(controls,m,v), int(m['id'],16), m.get('cycle_ms',100)/1000,0) for m,v in todo]
    env = dict(os.environ, PYTHONPATH=str(hmi), HMIEMU_QEMU=str(qemu),
               HMIEMU_PYTHON=sys.executable, HMIEMU_RUN_LIMIT=str(a.seconds+20), HMIEMU_DEV_BOARDLOG='0')
    for name in list(env):
        if name.startswith('HMIEMU_DEV_') and name != 'HMIEMU_DEV_BOARDLOG':
            env.pop(name)
    cmd = [sys.executable,'-m','hmiemu','run','supra-mid','--work',str(work),'--json']
    receipt['command'] = cmd
    log = (out/'boot-events.jsonl').open('w')
    err = (out/'boot-stderr.log').open('w')
    boot = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=log, stderr=err, start_new_session=True)
    hold = subprocess.Popen(['/usr/bin/caffeinate','-i','-w',str(boot.pid)])
    start_wall = time.time_ns()
    start = time.monotonic()
    stop = threading.Event()
    sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    thread = None
    def feed(port):
        while not stop.is_set():
            now = time.monotonic()
            for i,(msg,ident,period,due) in enumerate(messages):
                if now >= due:
                    sock.sendto(pack_can(ident,msg.next()), ('127.0.0.1',port))
                    messages[i] = (msg,ident,period,now+period)
            stop.wait(.01)
    try:
        ports_path = work/'supra-mid/run/ports.json'
        while time.monotonic()-start < 20 and boot.poll() is None:
            if ports_path.exists():
                ports = json.loads(ports_path.read_text())
                if ports['pid'] == boot.pid:
                    break
            time.sleep(.1)
        else:
            raise RuntimeError('No current paired runtime ports')
        receipt['ports'] = ports
        thread = threading.Thread(target=feed,args=(ports['can'][0]['port'],),daemon=True)
        thread.start()
        for checkpoint in range(15,a.seconds+1,15):
            while time.monotonic()-start < checkpoint and boot.poll() is None:
                time.sleep(.1)
            if boot.poll() is not None:
                raise RuntimeError('Runtime exited before bounded observation completed')
            row = dict(seconds=time.monotonic()-start, files={})
            for display in ('hud','cluster'):
                f = work/f'supra-mid/out/{display}.png'
                if f.exists():
                    data = f.read_bytes()
                    mtime = f.stat().st_mtime_ns
                    dest = out/f'boot-{checkpoint:03d}-{display}.png'
                    dest.write_bytes(data)
                    row['files'][display] = dict(path=dest.name,sha256=sha(dest),mtime_ns=mtime,fresh=mtime>start_wall)
            receipt['frames'].append(row)
            print(json.dumps(row),flush=True)
    except BaseException as e:
        receipt['errors'].append(repr(e))
        raise
    finally:
        stop.set()
        if thread: thread.join(2)
        sock.close()
        if boot.poll() is None: boot.terminate()
        try: boot.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(boot.pid, signal.SIGKILL)
            boot.wait()
        hold.wait(timeout=5)
        log.close(); err.close()
        receipt['exit_code'] = boot.returncode
        receipt['originals_unchanged'] = all(sha(source/x['name'])==x['sha256'] for x in checked)
        receipt['source_application_unchanged'] = sha(gp)==receipt['source_application_sha256']
        receipt['process_stopped'] = boot.poll() is not None
        receipt['fresh_both_displays'] = any(set(x['files'])=={'hud','cluster'} and all(f['fresh'] for f in x['files'].values()) for x in receipt['frames'])
        (out/'runtime-result.json').write_text(json.dumps(receipt,indent=2)+'\n')
        assert receipt['originals_unchanged'] and receipt['source_application_unchanged']


if __name__ == '__main__':
    main()
