#!/usr/bin/env python3
"""Execute the exact-008 interprocessor receive owners, offline.

This is NOT a MOST endpoint test. IPC module/descriptor IDs are not FBlocks.
Original paired-emulator frames are replayed into the native L3 input buffer;
native L4 parsing, queues and descriptor lookup run with the retained RAM owner.
Mutex/event OS boundaries are inert fixtures. Cache publication is intercepted
before mutation. Other L3 callbacks are recorded, not executed. The receive
task is explicitly invoked after each frame: no automatic scheduling claim.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *

CODE_SHA = '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
RAM_SHA = 'c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a'
AUX_SHA = '1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'
LINK_SHA = 'fe00c9516635897755e5f0f2d37973194cc103768a3b4e64c6bb19edf54d78b8'
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Native:
    def __init__(self, code, ram):
        self.u = u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        for addr, data in ((0x10000, code), (0xc60000, ram)):
            u.mem_map(addr, (len(data) + 4095) & ~4095)
            u.mem_write(addr, data)
        u.mem_map(0x9000000, 0x100000)
        self.events = []
        self.stores = []
        self.callbacks = []
        self.descriptors = []
        self.instructions = 0
        self.frame = None
        u.hook_add(UC_HOOK_CODE, self.hook)

    def read(self, a, n):
        return bytes(self.u.mem_read(a, n))

    def word(self, a):
        return struct.unpack('<I', self.read(a, 4))[0]

    def ret(self, value=0):
        self.u.reg_write(UC_ARM_REG_R0, value)
        self.u.reg_write(UC_ARM_REG_PC, self.u.reg_read(UC_ARM_REG_LR))

    def hook(self, u, pc, size, _):
        self.instructions += 1
        if pc in (0x139794, 0x13979a):  # only OS lock/unlock, not a parser
            self.ret()
        elif pc == 0x1397d2:
            self.events.append({'frame': self.frame, 'args': [u.reg_read(r) for r in REGS[:2]]})
            self.ret()
        elif pc in (0x13d016, 0x10e6e2, 0x13db00, 0x17c86a, 0x1428fc):
            self.callbacks.append({'frame': self.frame, 'pc': hex(pc), 'args': [u.reg_read(r) for r in REGS[:3]], 'boundary': 'not executed'})
            self.ret()
        elif pc == 0x1426f0:
            self.descriptors.append({'frame': self.frame, 'id': u.reg_read(REGS[0]), 'bytes': u.reg_read(REGS[2])})
        elif pc == 0x142388:
            args = [u.reg_read(r) for r in REGS]
            interface, item, data, status = args
            owner = self.word(0x48ba00 + interface * 8) + item * 16
            n = struct.unpack('<H', self.read(owner + 8, 2))[0]
            self.stores.append({'frame': self.frame, 'interface': interface, 'item': item,
                'descriptor': self.descriptors[-1]['id'],
                'owner': hex(owner), 'data': self.read(data, n).hex(), 'status': status,
                'boundary': 'stopped before cache mutation; no consumer/render claim'})
            self.ret()

    def call(self, pc, *args):
        for r, v in zip(REGS, args):
            self.u.reg_write(r, v)
        self.u.reg_write(UC_ARM_REG_SP, 0x90f0000)
        self.u.reg_write(UC_ARM_REG_LR, 0x90ffff1)
        self.u.emu_start(pc | 1, 0x90ffff0, count=200000)
        assert self.u.reg_read(UC_ARM_REG_PC) == 0x90ffff0, hex(self.u.reg_read(UC_ARM_REG_PC))
        return self.u.reg_read(REGS[0])


def frames(path):
    """Preserve physical-line provenance; never join across incomplete chunks."""
    pending = []
    index = 0
    for line_no, line in enumerate(path.read_text().splitlines(), 1):
        if not line.startswith('x '):
            continue
        raw = bytes.fromhex(line[2:])
        if len(raw) != 16:
            if pending:
                yield {'index': index, 'lines': [n for n, _ in pending], 'error': 'incomplete physical frame'}
                index += 1
            pending = []
            continue
        pending.append((line_no, raw))
        if len(pending) == 4:
            raw = b''.join(x for _, x in pending)
            frame = b''.join(raw[i:i+4][::-1] for i in range(0, 64, 4))
            yield {'index': index, 'lines': [n for n, _ in pending], 'frame': frame,
                   'crc_valid': zlib.crc32(frame[:60]) == int.from_bytes(frame[60:], 'big')}
            index += 1
            pending = []


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--max-frames', type=int, default=500)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    root = a.workspace.resolve()
    codepath = root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
    rampath = root/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin'
    linkpath = root/'outputs/v3-nbtevo-render-20261220/runtime-a/work/supra-mid/run/link.in'
    code, ram = codepath.read_bytes(), rampath.read_bytes()
    assert digest(code) == CODE_SHA and digest(ram) == RAM_SHA
    assert digest(linkpath.read_bytes()) == LINK_SHA
    n = Native(code, ram)
    assert n.read(0xd59d58+4, 2) == n.read(0xd59d58+16, 2) == bytes(2), 'Retained L4 queues must start empty'
    # The ROM count and lookup establish bounds; pointers are never supplied by us.
    count = n.read(0x48b198, 1)[0]
    assert count == 6
    modules = []
    for ix in range(count):
        addr = 0x48b264 + ix * 12
        module, channels, _, callback, table = struct.unpack('<BBHII', n.read(addr, 12))
        assert n.call(0x1394a8, module) == addr
        items = []
        for j in range(channels):
            itemaddr = table+j*8
            ident, size, data = struct.unpack('<HHI', n.read(itemaddr, 8))
            assert n.call(0x1394d0, addr, ident) == itemaddr
            items.append({'id': ident, 'capacity': size, 'buffer': hex(data)})
        modules.append({'module': module, 'address': hex(addr), 'callback': hex(callback), 'channels': items})
    # Negative lookups concern this IPC namespace, explicitly NOT a MOST rejection.
    negatives = {hex(i): n.call(0x1394a8, i) for i in (0, 0x82, 0xff)}
    assert not any(negatives.values())
    assert n.read(0xd5cd38, 64) == bytes(64)
    # Exact companion FP ROM supplies a separate bounded native module lookup.
    auxpath = root/'outputs/hud-external-command-2026-11-30/decoded008/5ffb-01000000-flash.bin'
    aux = auxpath.read_bytes()
    assert digest(aux) == AUX_SHA
    au = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    au.mem_map(0x1000000, (len(aux)+4095)&~4095)
    au.mem_write(0x1000000, aux)
    au.mem_map(0x9000000, 0x100000)
    def acall(pc, *args):
        for reg, value in zip(REGS, args): au.reg_write(reg, value)
        au.reg_write(UC_ARM_REG_SP, 0x90f0000)
        au.reg_write(UC_ARM_REG_LR, 0x90ffff1)
        au.emu_start(pc|1, 0x90ffff0, count=10000)
        assert au.reg_read(UC_ARM_REG_PC) == 0x90ffff0
        return au.reg_read(REGS[0])
    auxcount = aux[0x1154d94-0x1000000]
    assert auxcount == 5
    auxmodules = []
    for ix in range(auxcount):
        addr = 0x1154dd8+12*ix
        module, channels, _, callback, table = struct.unpack_from('<BBHII', aux, addr-0x1000000)
        assert acall(0x1060552, module) == addr
        items = []
        for j in range(channels):
            itemaddr = table+j*8
            ident, size, data = struct.unpack_from('<HHI', aux, itemaddr-0x1000000)
            assert acall(0x106058a, addr, ident) == itemaddr
            items.append({'id': ident, 'capacity': size, 'buffer': hex(data)})
        auxmodules.append({'module':module,'address':hex(addr),'callback':hex(callback),'channels':items})
    for ident in range(256):
        assert bool(n.call(0x1394a8, ident)) == (ident in {m['module'] for m in modules})
        assert bool(acall(0x1060552, ident)) == (ident in {m['module'] for m in auxmodules})
    report = {'scope': __doc__, 'argv': sys.argv, 'python': sys.version, 'inputs': [
        {'path': str(codepath), 'sha256': digest(code)},
        {'path': str(rampath), 'sha256': digest(ram)},
        {'path': str(auxpath), 'sha256': digest(aux)},
        {'path': str(linkpath), 'sha256': digest(linkpath.read_bytes())}],
        'modules': modules, 'ipc_namespace_negative_controls': negatives,
        'function_processor_modules': auxmodules, 'module_lookup_domain_checks': 512,
        'fallback_callbacks': [n.word(0xd5cd38+i*4) for i in range(16)],
        'frames': [], 'failures': [], 'controls': []}
    try:
        # Real sender header/CRC implementation and real receiver parser. These
        # deliberately small synthetic controls test framing, not MOST admission.
        def record(native, ident, payload):
            native.u.mem_write(0x9001000, payload)
            native.u.mem_write(0x90f0000, struct.pack('<I',0))
            native.call(0x13ba20, 0x9002000, ident, len(payload), 0)
            native.call(0x13ba88, 0x9002000, 0x9001000, len(payload))
            return native.read(0x9002000,7)+payload
        for label, fragments, corrupt in [('whole',None,False), ('fragmented',[1,1,2,3,1,1],False),
                                         ('bad-payload-crc',None,True), ('coalesced',None,False),
                                         ('unknown-descriptor',None,False)]:
            c = Native(code, ram)
            # Finish a partial retained receive record only by running the
            # original parser over ordinary complete framed records. No state
            # field, callback, admission predicate or owner pointer is patched.
            wire = record(c, 0xc2 if label!='unknown-descriptor' else 0xfff, b'\x00\x01')
            if corrupt: wire = wire[:-1]+bytes([wire[-1]^1])
            if label=='coalesced': wire += record(c,0xc2,b'\x01\x01')
            chunks = [wire] if fragments is None else []
            if fragments is not None:
                offset=0
                for count_ in fragments:
                    chunks.append(wire[offset:offset+count_]); offset+=count_
                assert offset == len(wire)
            for chunk in chunks:
                c.u.mem_write(0x9003000,chunk)
                c.call(0x13bc8a, 1, len(chunk), 0x9003000)
                c.call(0x13bbd4)
            expected = 0 if corrupt or label=='unknown-descriptor' else 2 if label=='coalesced' else 1
            assert len(c.stores)==expected, (label,len(c.stores),expected)
            report['controls'].append({'name':label,'input_hex':wire.hex(),'chunks':[len(x) for x in chunks],
                'descriptor_dispatches':c.descriptors,'stores':c.stores,'expected_stores':expected,
                'evidence':'synthetic framing control through unchanged native code; not MOST traffic'})
        for f in frames(linkpath):
            if f['index'] >= a.max_frames:
                break
            raw = f.pop('frame', None)
            if raw is not None:
                f.update(raw_hex=raw.hex(), sequence=raw[2], length=int.from_bytes(raw[:2], 'big'))
            report['frames'].append(f)
            if not raw or not f['crc_valid'] or f['length'] > 57:
                continue
            n.frame = f['index']
            # Native L3 parser starts after the already validated physical CRC.
            n.u.mem_write(0xd09ec0, raw)
            before = len(n.stores)
            n.call(0x13939a)
            n.call(0x13bbd4)  # disclosed OS receive-task scheduling boundary
            f['stores'] = len(n.stores)-before
        inventory = json.loads((root/'outputs/v3-receiver-adapters-2026-12-03/native-inventory.json').read_text())
        assert inventory['code_sha256']==CODE_SHA
        for store in n.stores:
            owner = inventory['rows'][store['descriptor']]
            assert (store['interface'],store['item'],store['owner']) == (owner['interface'],owner['item'],owner['cache_entry'])
        report['prior_owner_join'] = {'every_store_matches':True,
            'unique_descriptors':len({s['descriptor'] for s in n.stores}),
            'unique_owners':len({s['owner'] for s in n.stores}),
            'inventory_sha256':digest((root/'outputs/v3-receiver-adapters-2026-12-03/native-inventory.json').read_bytes())}
        assert n.read(0xd5cd38,64)==bytes(64)
    except Exception as exc:
        report['failures'].append({'type': type(exc).__name__, 'message': str(exc),
            'pc': hex(n.u.reg_read(UC_ARM_REG_PC)), 'frame': n.frame})
        raise
    finally:
        report.update(descriptors=n.descriptors, stores=n.stores, events=n.events,
                      other_callbacks=n.callbacks, native_instructions=n.instructions,
                      accepted=not report['failures'] and bool(n.stores),
                      original_inputs_unchanged=digest(codepath.read_bytes())==CODE_SHA and digest(rampath.read_bytes())==RAM_SHA and digest(auxpath.read_bytes())==AUX_SHA)
        (a.output/'result.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps({k: report[k] for k in ('accepted','native_instructions','failures','original_inputs_unchanged')}))
        print(json.dumps({'frames': len(report['frames']), 'descriptors': len(n.descriptors), 'stores': len(n.stores)}))


if __name__ == '__main__':
    main()
