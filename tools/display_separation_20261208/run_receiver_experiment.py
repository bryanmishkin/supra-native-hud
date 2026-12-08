#!/usr/bin/env python3
"""Fresh, bounded paired008 boot followed by one local external-input client."""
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

from PIL import Image


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        while data := source.read(1048576):
            value.update(data)
    return value.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('client_args', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    lab = args.lab.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    work = lab / 'runs' / output.name
    runtime = work / 'supra-mid'
    runtime.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((lab / 'receipts/prepared008-recovery.json').read_text())
    expected = {Path(row['file']).name: row['sha256'] for row in manifest['files']}
    for name, sha in expected.items():
        source = lab / 'private-inputs/prepared008' / name
        if digest(source) != sha:
            raise RuntimeError('Original runtime identity changed: ' + name)
        shutil.copyfile(source, runtime / name)
    before = {name: digest(runtime / name) for name in expected}
    if before != expected:
        raise RuntimeError('Fresh runtime copy identity mismatch')
    (output / 'firmware-before.json').write_text(json.dumps(before, indent=2) + '\n')

    sys.path.insert(0, str(lab / 'HMIEmu'))
    from hmiemu.probe import load_controls, plan, Message
    from hmiemu.ports.endpoints import pack_can

    env = dict(os.environ, PYTHONPATH=str(lab / 'HMIEmu'),
               HMIEMU_QEMU=str(lab / 'receiver-work/tools/qemu/build/qemu-system-arm'),
               HMIEMU_PYTHON=sys.executable, HMIEMU_RUN_LIMIT='300',
               HMIEMU_DEV_BOARDLOG='0', HMIEMU_HOST_EGL='1',
               LIBGL_ALWAYS_SOFTWARE='1', HMIEMU_RENDER_STATS='1')
    for key in tuple(env):
        if key.startswith('HMIEMU_DEV_') and key != 'HMIEMU_DEV_BOARDLOG':
            env.pop(key)
    log = (output / 'boot-events.jsonl').open('w')
    err = (output / 'boot-stderr.log').open('w')
    boot = subprocess.Popen(
        [sys.executable, '-m', 'hmiemu', 'run', 'supra-mid', '--work', str(work), '--json'],
        env=env, stdin=subprocess.PIPE, stdout=log, stderr=err, start_new_session=True,
    )
    start = time.monotonic()
    stop = threading.Event()
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.bind(('127.0.0.1', 0))
    controls = load_controls('supra-mid')
    planned, error = plan(controls, 'ignition', ['on'])
    if error:
        raise RuntimeError(error)
    messages = [(Message(controls, message, values), int(message['id'], 16),
                 message.get('cycle_ms', 100) / 1000, 0)
                for message, values in planned]

    def feed(port):
        while not stop.is_set():
            now = time.monotonic()
            for index, (message, ident, period, due) in enumerate(messages):
                if now >= due:
                    udp.sendto(pack_can(ident, message.next()), ('127.0.0.1', port))
                    messages[index] = (message, ident, period, now + period)
            stop.wait(0.01)

    thread = None
    client = None
    failure = None
    client_code = None
    observations = []
    try:
        port = None
        while time.monotonic() - start < 15 and boot.poll() is None:
            announcement = runtime / 'run/ports.json'
            if announcement.exists():
                ports = json.loads(announcement.read_text())
                if ports['pid'] == boot.pid:
                    port = ports['can'][0]['port']
                    break
            time.sleep(0.1)
        if port is None:
            raise RuntimeError('No fresh local emulator port announcement')
        thread = threading.Thread(target=feed, args=(port,), daemon=True)
        thread.start()
        while time.monotonic() - start < 75:
            if boot.poll() is not None:
                raise RuntimeError('Emulator ended before factory startup settled')
            time.sleep(0.1)
        references = {
            display: Image.open(lab / f'private-inputs/normal-reference-egl/{display}.png').convert('RGB').tobytes()
            for display in ('hud', 'cluster')
        }
        stable = 0
        deadline = time.monotonic() + 50
        while time.monotonic() < deadline:
            matched = {
                display: Image.open(runtime / f'out/{display}.png').convert('RGB').tobytes() == reference
                for display, reference in references.items()
            }
            stable = stable + 1 if all(matched.values()) else 0
            observations.append(dict(seconds=time.monotonic() - start, matched=matched))
            if stable >= 6:
                break
            time.sleep(0.5)
        if stable < 6:
            raise RuntimeError('Exact retained EGL factory baseline did not settle')
        time.sleep(15)
        for display, reference in references.items():
            if Image.open(runtime / f'out/{display}.png').convert('RGB').tobytes() != reference:
                raise RuntimeError('Factory display changed during final stability wait')
            shutil.copyfile(runtime / f'out/{display}.png', output / f'factory-{display}.png')
        (output / 'factory-readiness.json').write_text(json.dumps(dict(
            observations=observations, consecutive_exact=stable,
            additional_stable_seconds=15,
            reference='Retained successful paired008 Linux EGL positive-control baseline',
        ), indent=2) + '\n')

        replacements = {
            '{runtime}': str(runtime), '{output}': str(output / 'client'),
            '{hmiemu}': str(lab / 'HMIEmu'),
            '{profile}': str(lab / 'private-inputs/supra-profile.bin'),
            '{reference}': str(lab / 'private-inputs/normal-reference-egl'),
        }
        extra = args.client_args[1:] if args.client_args[:1] == ['--'] else args.client_args
        argv = [sys.executable, str(args.client.resolve())] + [replacements.get(value, value) for value in extra]
        (output / 'client-inputs.json').write_text(json.dumps(dict(
            argv=argv, client_sha256=digest(args.client.resolve()),
            python=sys.executable, emulator_work=str(work),
        ), indent=2) + '\n')
        shutil.copyfile(args.client, output / 'executed-client.py')
        with (output / 'client.log').open('w') as client_log:
            client = subprocess.Popen(argv, env=env, stdout=client_log, stderr=client_log)
            try:
                client_code = client.wait(timeout=min(180, max(1, 265 - (time.monotonic() - start))))
            except subprocess.TimeoutExpired:
                client.send_signal(signal.SIGINT)
                try:
                    client.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    client.kill()
                    client.wait()
                raise RuntimeError('Client exceeded its bounded replay window')
        if client_code:
            raise RuntimeError('Client exited with code ' + str(client_code))
        time.sleep(5)
    except BaseException as exc:
        failure = repr(exc)
    finally:
        if client is not None and client.poll() is None:
            client.send_signal(signal.SIGINT)
            try:
                client.wait(timeout=15)
            except subprocess.TimeoutExpired:
                client.kill()
                client.wait()
        stop.set()
        if thread:
            thread.join(2)
        udp.close()
        if boot.poll() is None:
            boot.terminate()
        try:
            boot.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(boot.pid, signal.SIGKILL)
            boot.wait()
        log.close()
        err.close()
        after = {name: digest(runtime / name) for name in expected}
        (output / 'firmware-after.json').write_text(json.dumps(after, indent=2) + '\n')
        logs = output / 'emulator-logs'
        logs.mkdir()
        for name in ('ports.json', 'kss.txt', 'gss.txt', 'render.txt', 'render_notes.txt',
                     'spool.txt', 'q_ser0.txt', 'q_ser1.txt', 'k_log.txt', 'q_log.txt'):
            source = runtime / 'run' / name
            if source.is_file():
                shutil.copyfile(source, logs / name)
        (output / 'factory-observations.json').write_text(json.dumps(observations, indent=2) + '\n')
        report = dict(
            client_exit=client_code, boot_exit=boot.returncode, error=failure,
            seconds=time.monotonic() - start,
            all_eight_runtime_images_unchanged=before == after,
            original_baseline_unchanged=all(digest(lab / 'private-inputs/prepared008' / name) == sha for name, sha in expected.items()),
            unrendered_chunks_at_end=len(list((runtime / 'run/spool').glob('*.chk'))),
            scope='Fresh retained prepared008 baseline; normal external ignition CAN and local Guidance ingress; recorded Linux EGL context and destination-clear host corrections; no debugger, additional firmware changes, or vehicle access.',
        )
        (output / 'run-result.json').write_text(json.dumps(report, indent=2) + '\n')
        shutil.copyfile(__file__, output / 'executed-run-harness.py')
        print(json.dumps(report), flush=True)
    return 0 if failure is None and before == after else 1


if __name__ == '__main__':
    raise SystemExit(main())
