"""Read the initialized OS ResourceManager namespace in an isolated emulator.

No native calls or memory/register writes. A temporary instruction breakpoint
establishes the existing application mapping; it is removed before memory reads.
This is a current emulator namespace snapshot, not a physical service census.
"""
import json
import hashlib
import socket
import struct
import sys


def exercise(ctx):
    sys.path.insert(0, str(ctx['root'] / 'work/hmiemu-reference/hmiemu/run'))
    from qgdb import G

    class Reader(G):
        def __init__(self):
            self.k = socket.create_connection(('127.0.0.1', 13347), timeout=5)
            self.buf = b''
            self.bps = set()
            self.cmd('qSupported')

        def cmd(self, command):
            self.send(command)
            result = self.recv(5)
            if result is None:
                raise TimeoutError(command)
            return result

    reader = Reader()
    report = {'scope': __doc__, 'reads': [], 'detached': False}
    installed = False
    try:
        reader.k.sendall(b'\x03')
        response = reader.recv(.1)
        if response is None:
            response = reader.cmd('?')
        assert response.startswith((b'T', b'S')), response
        assert reader.cmd('Z1,19c588,2') == b'OK'
        installed = True
        reader.send('c')
        assert reader.recv(10) is not None
        assert reader.regs()[15] == 0x19C588
        report['pc'] = '0x19c588'
        assert reader.cmd('z1,19c588,2') == b'OK'
        installed = False
        def save(label, address, length):
            data = reader.mem(address, length)
            assert len(data) == length, (label, len(data), length)
            (ctx['out'] / (label+'.bin')).write_bytes(data)
            report['reads'].append(dict(label=label, address=hex(address), bytes=length,
                sha256=hashlib.sha256(data).hexdigest()))
            return data
        save('system-resource-ranges', 0x40B03B80, 0x40)
        save('name-lookup-context', 0x41048A50, 0x10)
        save('module-registration-state', 0x4104A350, 0x10)
        owner = save('resource-manager', 0x40B03E00, 0x30)
        table, accounting, pool = struct.unpack_from('<3I', owner, 0x20)
        # Exact pointers supplied by the retained initializer, not guessed heap objects.
        assert (table, accounting, pool) == (0x408F2BE0, 0x40B03E00, 0x408F3BE0)
        save('resource-hash-buckets', table, 1024*4)
        raw = save('resource-records', pool, 500*300)
        # Descriptor pointer at record+0x120. Bound all observations and record
        # the original address; no state is substituted for unreadable objects.
        heads = struct.unpack('<1024I', (ctx['out']/'resource-hash-buckets.bin').read_bytes())
        active=set()
        for head in heads:
            chain=set()
            while head != 500:
                assert 0 <= head < 500 and head not in chain
                chain.add(head);active.add(head)
                head=struct.unpack_from('<I',raw,head*300+0x128)[0]
        report['active_slots']=sorted(active)
        for slot in sorted(active):
            ptr=struct.unpack_from('<I',raw,slot*300+0x120)[0]
            if ptr:
                # Read only the first descriptor; its type determines whether
                # further data is meaningful. Never follow it as executable code.
                assert 0x40000000 <= ptr < 0x60000000, hex(ptr)
                save(f'resource-{slot:03d}-descriptor', ptr, 16)
        assert reader.cmd('D') == b'OK'
        report['detached'] = True
    finally:
        if not report['detached']:
            try:
                if installed:
                    reader.cmd('z1,19c588,2')
                report['detached'] = reader.cmd('D') == b'OK'
            except Exception as error:
                report['detach_error'] = repr(error)
        (ctx['out'] / 'namespace-snapshot.json').write_text(json.dumps(report, indent=2)+'\n')
        reader.k.close()
