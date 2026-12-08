#!/usr/bin/env python3
"""Isolated source-guided one-byte coding variant followed by normal local ingress."""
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
    parser.add_argument('--variant-manifest', type=Path, required=True)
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
    copied = {name: digest(runtime / name) for name in expected}
    if copied != expected:
        raise RuntimeError('Fresh runtime copy identity mismatch')
    variant = json.loads(args.variant_manifest.read_text())
    if variant['input_file'] != 'k_image.bin' or variant['baseline_sha256'] != expected['k_image.bin']:
        raise RuntimeError('Unrecognized coding input')
    if variant['offset'] != 0x12d920 or variant['old_value'] != 0x19 or variant['new_value'] != 0x18:
        raise RuntimeError('Variant differs from source-guided authorized coding change')
    proof = Path(variant['native_proof_file'])
    if digest(proof) != variant['native_proof_sha256']:
        raise RuntimeError('Native proof identity mismatch')
    original = (runtime / 'k_image.bin').read_bytes()
    changed = bytearray(original)
    if changed[variant['offset']] != variant['old_value']:
        raise RuntimeError('Coding byte has unexpected baseline value')
    changed[variant['offset']] = variant['new_value']
    differences = [index for index, (a, b) in enumerate(zip(original, changed)) if a != b]
    if differences != [variant['offset']] or hashlib.sha256(changed).hexdigest() != variant['variant_sha256']:
        raise RuntimeError('Variant identity or one-byte scope mismatch')
    (runtime / 'k_image.bin').write_bytes(changed)
    before = {name: digest(runtime / name) for name in expected}
    if [name for name in expected if before[name] != expected[name]] != ['k_image.bin']:
        raise RuntimeError('Unexpected runtime input change')
    graphics = lab / 'private-inputs/original-graphics-008.bin'
    graphics_before = digest(graphics)
    if graphics_before != '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e':
        raise RuntimeError('Original graphics application identity mismatch')
    applied = dict(variant, changed_offsets=differences, changed_byte_count=len(differences),
                   original_bytes=len(original), variant_bytes=len(changed),
                   original_graphics_application_sha256=graphics_before,
                   all_other_prepared_inputs_identical=True,
                   applied_only_to_fresh_runtime_copy=True)
    (output / 'configuration-variant-applied.json').write_text(json.dumps(applied, indent=2) + '\n')
    shutil.copyfile(args.variant_manifest, output / 'executed-variant-manifest.json')
    shutil.copyfile(proof, output / 'native-coding-proof.json')
    (output / 'prepared-baseline-hashes.json').write_text(json.dumps(expected, indent=2) + '\n')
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
            original_graphics_application_unchanged=digest(graphics) == graphics_before,
            runtime_changes_relative_to_prepared_baseline=['k_image.bin'],
            configuration_changed_byte_count=1,
            configuration_variant_sha256=variant['variant_sha256'],
            unrendered_chunks_at_end=len(list((runtime / 'run/spool').glob('*.chk'))),
            scope='Fresh prepared008 copy with exactly one source-guided factory-coding byte changed in k_image.bin at 0x12d920 from 0x19 to 0x18. This is synthetic cluster navigation configuration, not an ordinary application destination selector. Original graphics application and seven other runtime inputs unchanged. Normal external ignition CAN and local Guidance ingress; recorded Linux EGL context and destination-clear host corrections; no debugger or vehicle access.',
        )
        (output / 'run-result.json').write_text(json.dumps(report, indent=2) + '\n')
        shutil.copyfile(__file__, output / 'executed-run-harness.py')
        print(json.dumps(report), flush=True)
    return 0 if failure is None and before == after and report['original_baseline_unchanged'] and report['original_graphics_application_unchanged'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
