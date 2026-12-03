"""Read only the initialized OS lookup context and loader section descriptors.

Loaded as read_service_state.py by the established isolated paired runner.
No calls, register writes, memory writes, uploaded programs or new endpoints.
"""
import json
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
        for label, address, count in [
            ('loader_pages_cached_handle', 0x410488F4, 1),
            ('name_lookup_fallback_and_context', 0x41048A54, 2),
            ('loadertext_descriptor', 0x408DA8C4, 6),
            ('download_descriptor', 0x408DAD24, 6),
            ('download_region_descriptor', 0x408DAD48, 6),
        ]:
            data = reader.mem(address, count*4)
            assert len(data) == count*4, (label, len(data))
            report['reads'].append(dict(label=label, address=hex(address),
                values=[hex(x) for x in struct.unpack('<'+'I'*count, data)]))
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
        (ctx['out'] / 'loader-runtime-state.json').write_text(json.dumps(report, indent=2)+'\n')
        reader.k.close()
