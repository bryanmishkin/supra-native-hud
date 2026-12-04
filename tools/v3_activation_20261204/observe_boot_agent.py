#!/usr/bin/env python3
"""Boot a private GP copy and observe native startup, never application admission.

The only optional image edit is the existing Cortex-A9 cache compatibility
branch. Hardware pins are modeled through QEMU's GPIO input facility. Native
resource checks and loading policy remain unchanged. No guest memory/register
writes, injected calls or vehicle connection. The optional legacy inquiry sends
only printable protocol-discovery text to the isolated emulator's native agent.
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
              'gipc': [0x4081f5aa, 0x4081f5b4, 0x4081f65c],
              'bindings': [0x40888ce8, 0x40817b34, 0x40817c3c],
              'fec-rx': [0x40817b34, 0x40817c3c] + [0x40818c52] * 50,
              'fec-property': [0x40817b34, 0x40817c3c, 0x4081b5fc] + [0x40818c52] * 50,
              'fec-owner': [0x40817b34, 0x40817c3c, 0x40906cd6, 0x4092430c, 0x4081b5fc] + [0x40818c52] * 50,
              'autoip': [0x40817b34, 0x40817c3c, 0x408b3840] + [0x40818c52] * 50,
              'dhcp-publication': [0x40817b34, 0x40817c3c, 0x40906e98] + [0x40818c52] * 50,
              'rx-gate': [0x40817b34, 0x40817c3c] + [0x4086b90e] * 50}.get(mode, [0x4091f168] * 80)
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
            if mode == 'rx-gate' and bp == 0x4086b90e:
                raw = g.mem(regs[7], min(regs[6], 160))
                event.update(frame_prefix=raw.hex(), frame_bytes=regs[6],
                             incoming_interface=regs[0], selected_debug_interface=regs[1],
                             interface_flag=g.mem(regs[5]+0x759, 1).hex())
                from boot_agent_probe import udp_fields
                parsed = udp_fields(raw)
                event['is_inquiry'] = bool(parsed and parsed[0:2] == (40000, 2220))
            if mode == 'bindings' and bp == 0x40888ce8:
                event['requested_name'] = g.mem(regs[13]+0x44, 16).split(b'\0', 1)[0].decode('ascii')
            if mode == 'fec-owner' and bp == 0x4092430c:
                event.update(property_id=hex(regs[1]), property_owner=hex(regs[0]),
                             property_callback=hex(regs[3]),
                             property_owner_prefix=g.mem(regs[0], 256).hex())
            if mode == 'autoip' and bp == 0x408b3840:
                event.update(native_configuration_index=hex(regs[6]),
                             assigned_ipv4=hex(regs[7]), network_interface=hex(regs[11]))
            if mode == 'dhcp-publication' and bp == 0x40906e98:
                event.update(interface_index=regs[0], address_value=g.mem(regs[1], 4).hex(),
                             native_caller_return=hex(regs[14]))
            if mode in ('fec-property', 'fec-owner') and bp == 0x4081b5fc:
                event.update(owner=hex(regs[6]),
                             original_address_property=g.mem(regs[13]+0xc, 4).hex(),
                             native_network_context=g.mem(0x43a95130, 36).hex())
            if mode in ('fec-rx', 'fec-property', 'fec-owner', 'autoip', 'dhcp-publication') and bp == 0x40818c52 and regs[3]:
                address, size, token = struct.unpack('<3I', g.mem(regs[2], 12))
                raw = g.mem(address, min(size, 160))
                event.update(frame_prefix=raw.hex(), frame_bytes=size, owner=hex(regs[1]),
                             owner_configuration=g.mem(regs[1]+0x158, 16).hex(), token=hex(token))
                from boot_agent_probe import udp_fields
                parsed = udp_fields(raw)
                event['is_inquiry'] = bool(parsed and parsed[0:2] == (40000, 2220))
            events.append(event)
            if mode == 'regions' and regs[0]:
                break
            if mode in ('rx-gate', 'fec-rx', 'fec-property', 'fec-owner', 'autoip', 'dhcp-publication') and event.get('is_inquiry'):
                break
            if mode in ('regions', 'rx-gate', 'fec-rx', 'fec-property', 'fec-owner', 'autoip', 'dhcp-publication'):
                g.cmd('s')
    else:
        g.send('c')
        time.sleep(20)
        g.k.sendall(b'\x03')
        g.recv(3)
    regs = g.regs()
    snap = {'read_only_observer': True, 'events': events,
            'registers': [hex(x) for x in regs], 'memory': {}}
    for a, n in ((0x4319f088, 4), (0x431e6c0c, 4), (0x4381dc7c, 20),
                 (0x433d3784, 4), (0x40953d04, 5), (0x40953d20, 5),
                 (0x4096a324, 8), (0x431eb758, 16),
                 (0x4096a42c, 5*0x32c),
                 (0x431ea4d8, 8), (0x43225f80, 4+5*0x9c)):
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
    ap.add_argument('--observe', choices=('none', 'regions', 'driver', 'gipc', 'rx-gate', 'bindings', 'fec-rx', 'fec-property', 'fec-owner', 'autoip', 'dhcp-publication'), default='none')
    ap.add_argument('--legacy-inquiry', action='store_true',
                    help='Send only a legacy protocol inquiry over the isolated emulator link')
    ap.add_argument('--dhcp-model', action='store_true',
                    help='Answer native DHCP with an isolated address-assignment fixture')
    ap.add_argument('--client-relay', action='store_true',
                    help='Expose one bounded loopback UDP client endpoint; no commands generated')
    ap.add_argument('--relay-control', action='store_true',
                    help='Verify relay with two host UDP legacy inquiries, not rtserv2')
    ap.add_argument('--relay-port', type=int, default=0)
    ap.add_argument('--relay-seconds', type=float, default=45)
    args = ap.parse_args()
    assert not args.dhcp_model or args.legacy_inquiry or args.client_relay
    assert not (args.legacy_inquiry and args.client_relay)
    assert not args.relay_control or args.client_relay
    assert not args.client_relay or (args.dhcp_model and args.observe == 'driver')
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
    (out/'source.py').write_bytes(Path(__file__).read_bytes())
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
    inquiry, relay = None, None
    if args.legacy_inquiry:
        from boot_agent_probe import Inquiry
        inquiry = Inquiry(peerport, uport, out, dhcp_model=args.dhcp_model)
        probe_source = Path(__file__).with_name('boot_agent_probe.py').read_bytes()
        manifest['inquiry_source_sha256'] = sha(probe_source)
        (out/'probe-source.py').write_bytes(probe_source)
    if args.client_relay:
        from agent_udp_relay import Relay
        relay = Relay(peerport, uport, out, client_port=args.relay_port,
                      seconds=args.relay_seconds)
        for name in ('agent_udp_relay.py', 'boot_agent_probe.py'):
            source = Path(__file__).with_name(name).read_bytes()
            manifest[name+'_sha256'] = sha(source)
            (out/name).write_bytes(source)
        manifest['client_relay'] = {'endpoint': relay.endpoint, 'seconds': args.relay_seconds,
                                    'control_queries': args.relay_control}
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
                    modeled_dhcp=args.dhcp_model,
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
            if inquiry:
                inquiry.start()
            if relay:
                relay.start()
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
                expected_count = {'driver': 2, 'gipc': 3, 'bindings': 3}.get(args.observe)
                assert len(snap['events']) == expected_count if expected_count else bool(snap['events'])
            observer.k.close()
            observer = None
            if relay:
                if args.relay_control:
                    from agent_udp_relay import inquiry_control
                    result['relay_control'] = inquiry_control(relay)
                else:
                    print(json.dumps({'client_endpoint': relay.endpoint,
                                      'readiness_file': str(out/'relay-ready.json')}), flush=True)
                    relay.done.wait(timeout=args.relay_seconds+1)
                assert relay.error is None, relay.error
            elif inquiry:
                inquiry.done.wait(timeout=35)
            else:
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
        if inquiry:
            probe = inquiry.finish()
            result['legacy_inquiry_reply'] = probe['reply']
            result['legacy_inquiry_error'] = probe['error']
        if relay:
            relay_result = relay.finish()
            result['relay_error'] = relay_result['error']
            result['relay_counts'] = relay_result['counts']
        result.update(inputs_unchanged=all(sha(Path(s['file']).read_bytes()) == s['sha256'] for s in sections),
                      only_owned_process_stopped=True, elapsed_seconds=time.monotonic()-started,
                      exit_code=process.returncode if process else None)
        save(out/'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
