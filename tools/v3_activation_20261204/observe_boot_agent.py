#!/usr/bin/env python3
"""Boot a private GP copy and observe native startup, never application admission.

The only optional image edit is the existing Cortex-A9 cache compatibility
branch. Hardware pins are modeled through QEMU's GPIO input facility. Native
resource checks and loading policy remain unchanged. No guest memory/register
writes, injected calls, vehicle connection or external payload delivery.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import struct
import subprocess
import sys
import time

from verify_boot_agent import KERNEL_SHA


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def free_port(kind):
    with socket.socket(socket.AF_INET, kind) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def boot_stub(entry, writes):
    code = []
    n = 3 * len(writes)
    for i, pair in enumerate(writes):
        code.extend((0xe59f3000 | ((n + 6 + 2*i - (3*i + 2))*4),
                     0xe59f4000 | ((n + 7 + 2*i - (3*i + 3))*4), 0xe5834000))
    code.extend((0xe3a00000, 0xe3a01000, 0xe59f2000, 0xe59ff000,
                 0x10000100, entry))
    for pair in writes:
        code.extend(pair)
    return struct.pack('<%dI' % len(code), *code)


def observation(g, mode):
    events = []
    deadline = time.monotonic() + 30
    points = {'driver': [0x40817b34, 0x40817c3c],
              'gipc': [0x4081f5aa, 0x4081f5b4, 0x4081f65c]}.get(mode, [0x4091f168] * 80)
    if mode != 'none':
        for bp in points:
            if time.monotonic() >= deadline:
                break
            assert g.cmd(f'Z1,{bp:x},2') == b'OK'
            g.send('c')
            hit = g.recv(max(0.01, deadline-time.monotonic()))
            if hit is None:
                g.k.sendall(b'\x03')
                g.recv(3)
            regs = g.regs()
            event = {'expected_pc': hex(bp), 'pc': hex(regs[15]),
                     'return': hex(regs[0]), 'registers': [hex(x) for x in regs]}
            assert g.cmd(f'z1,{bp:x},2') == b'OK'
            if hit is None or regs[15] != bp:
                event['boundary_not_reached'] = True
                events.append(event)
                break
            if mode == 'regions':
                desc = struct.unpack('<I', g.mem(regs[13]+0x28, 4))[0]
                raw = g.mem(desc, 32)
                name = struct.unpack_from('<I', raw, 24)[0]
                event.update(descriptor_address=hex(desc), descriptor=raw.hex(),
                             name=g.mem(name, 64).split(b'\0', 1)[0].decode('ascii'))
            events.append(event)
            if mode == 'regions' and regs[0]:
                break
            if mode == 'regions':
                g.cmd('s')
    else:
        g.send('c')
        time.sleep(20)
        g.k.sendall(b'\x03')
        g.recv(3)
    regs = g.regs()
    snap = {'read_only_observer': True, 'events': events,
            'registers': [hex(x) for x in regs], 'memory': {}}
    for a, n in ((0x4319f088, 4), (0x431e6c0c, 4), (0x4381dc7c, 20)):
        snap['memory'][hex(a)] = g.mem(a, n).hex()
    if mode == 'regions':
        table, count, other = struct.unpack('<3I', g.mem(0x433d12e0, 12))
        assert 0 < count < 150
        snap['region_table'] = {'address': hex(table), 'count': count,
                                'other': other, 'raw': g.mem(table, count*32).hex()}
    # Detach resumes normal native processing. It does not invoke any callback.
    assert g.cmd('D') == b'OK'
    return snap


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workspace', type=Path, required=True)
    ap.add_argument('--decoded', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--cache-model', action='store_true')
    ap.add_argument('--board-model', action='store_true')
    ap.add_argument('--layout', type=int, choices=(0, 4), default=0)
    ap.add_argument('--flash-mib', type=int, choices=(32, 128), default=128)
    ap.add_argument('--observe', choices=('none', 'regions', 'driver', 'gipc'), default='none')
    args = ap.parse_args()
    root, out = args.workspace.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sections = next(p['boot_sections'] for p in json.loads(
        (args.decoded / 'report.json').read_text())['packages'] if p['name'].startswith('flsl_'))
    assert len(sections) == 8 and sections[0]['sha256'] == KERNEL_SHA
    lo = min(s['address'] for s in sections)
    hi = max(s['address']+s['size'] for s in sections)
    img = bytearray(hi-lo)
    for s in sections:
        b = Path(s['file']).read_bytes()
        assert sha(b) == s['sha256'] and len(b) == s['size']
        img[s['address']-lo:s['address']-lo+len(b)] = b
    manifest = {'scope': __doc__, 'inputs': sections,
                'source_sha256': sha(Path(__file__).read_bytes()), 'edits': []}
    if args.cache_model:
        found = list(re.finditer(rb'\xd5\x0a\xe2\xe7\x01\x00\x50\xe3(...)\x0a', img, re.S))
        assert len(found) == 1
        offset = found[0].end()-1
        manifest['edits'].append({'address': hex(lo+offset), 'offset': hex(offset),
                                  'before': '0a', 'after': 'ea',
                                  'purpose': 'Cortex-A9 cache compatibility only'})
        img[offset] = 0xea
    (out/'image.bin').write_bytes(img)
    (out/'atags.bin').write_bytes(struct.pack('<5I', 5, 0x54410001, 0, 0x1000, 0)
        + struct.pack('<4I', 4, 0x54410002, 0x20000000, 0x10000000) + bytes(8))
    writes = [(0x20c403c, 0x10841), (0x20c4018, 0x222324), (0x922000, 2)] if args.board_model else []
    (out/'entry.bin').write_bytes(boot_stub(lo-0x30000000, writes))
    q = root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'
    gport, qtport = free_port(socket.SOCK_STREAM), free_port(socket.SOCK_STREAM)
    uport, peerport = free_port(socket.SOCK_DGRAM), free_port(socket.SOCK_DGRAM)
    assert gport != qtport and uport != peerport
    command = [str(q), '-M', 'minidig', '-smp', '1', '-m', '1G', '-display', 'none',
               '-monitor', 'none', '-serial', f'file:{out}/serial0.txt',
               '-serial', f'file:{out}/serial1.txt']
    for filename, address in [('image.bin', 0x10800000), ('atags.bin', 0x10000100), ('entry.bin', 0x10000000)]:
        command += ['-device', f'loader,file={out}/{filename},addr={address:#x},force-raw=on']
    command += ['-device', 'loader,addr=0x10000000,cpu-num=0', '-nic',
                f'socket,id=n0,udp=127.0.0.1:{peerport},localaddr=127.0.0.1:{uport}',
                '-object', f'filter-dump,id=cap0,netdev=n0,file={out}/ethernet.pcap',
                '-gdb', f'tcp:127.0.0.1:{gport}', '-S', '-action', 'watchdog=none',
                '-d', 'guest_errors', '-D', str(out/'qemu.log')]
    if args.layout:
        command += ['-qtest', f'tcp:127.0.0.1:{qtport},server=on,wait=off']
    overrides = {'MINIDIG_GTIMER_HZ': '396000000', 'MINIDIG_LOG': '1'}
    if args.board_model:
        overrides['MINIDIG_CFI'] = f'8000000:{args.flash_mib*1024*1024:x}'
    env = {k: v for k, v in os.environ.items() if not k.startswith('MINIDIG_')}
    env.update(overrides)
    manifest.update(argv=command, environment_overrides=overrides,
                    modeled_boot_registers=writes, modeled_strap_layout=args.layout,
                    physical_layout_verified=False, image_sha256=sha(img),
                    qemu_sha256=sha(q.read_bytes()))
    save(out/'manifest.json', manifest)
    sys.path.insert(0, str(root/'work/hmiemu-reference/hmiemu/run'))
    from qgdb import G

    class Reader(G):
        def send(self, packet):
            allowed = packet in ('qSupported', '?', 'g', 'p19', 'c', 's', 'D') or re.fullmatch(
                r'(?:m[0-9a-f]+,[0-9a-f]+|[Zz]1,[0-9a-f]+,2)', packet)
            assert allowed, 'Read-only startup observer rejected command'
            super().send(packet)

        def cmd(self, packet):
            self.send(packet)
            result = self.recv(3)
            if result is None:
                raise TimeoutError(packet)
            return result

    process, observer = None, None
    result = {'scope': 'Native startup only; no external application admission', 'passed': False}
    started = time.monotonic()
    try:
        with (out/'stdout.txt').open('x') as stdout, (out/'stderr.txt').open('x') as stderr:
            process = subprocess.Popen(command, cwd=out, env=env, stdout=stdout, stderr=stderr)
            time.sleep(1)
            if args.layout:
                with socket.create_connection(('127.0.0.1', qtport), timeout=3) as qt:
                    receipts = []
                    for pin in range(2, 7):
                        cmd = f'set_irq_in /machine/soc/gpio7 unnamed-gpio-in {pin} {int(pin==4)}\n'
                        qt.sendall(cmd.encode())
                        response = b''
                        while not response.endswith(b'\n'):
                            chunk = qt.recv(1024)
                            if not chunk:
                                raise EOFError('GPIO model channel closed')
                            response += chunk
                        assert response == b'OK\n'
                        receipts.append({'command': cmd.strip(), 'reply': response.decode().strip()})
                    save(out/'gpio-model.json', receipts)
            observer = Reader(gport)
            snap = observation(observer, args.observe)
            save(out/'snapshot.json', snap)
            if args.observe != 'none':
                assert all(not e.get('boundary_not_reached') for e in snap['events'])
                expected_count = {'driver': 2, 'gipc': 3}.get(args.observe)
                assert len(snap['events']) == expected_count if expected_count else bool(snap['events'])
            observer.k.close()
            observer = None
            time.sleep(5)
            result['passed'] = True
    except BaseException as e:
        result['error'] = repr(e)
        raise
    finally:
        if observer:
            observer.k.close()
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        result.update(inputs_unchanged=all(sha(Path(s['file']).read_bytes()) == s['sha256'] for s in sections),
                      only_owned_process_stopped=True, elapsed_seconds=time.monotonic()-started,
                      exit_code=process.returncode if process else None)
        save(out/'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
