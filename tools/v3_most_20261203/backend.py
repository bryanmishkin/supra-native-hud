"""Captured MOST owner -> native SocketIPC -> first OS I/O, offline only.

No networking is performed. Native factory fragments supply the default
configuration; channel/timer/thread handles and the connected-descriptor input
to the TX worker are explicit OS fixtures. A captured startup configuration
supplies IPC_IP_ADDRESS. This is not a booted HU or a receiver acceptance test.
"""
import argparse
import hashlib
import ipaddress
import json
import struct
from pathlib import Path
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import *
from native_chb import ROOT, STOP
from runtime_fixture import setup

SOCKET_SHA = 'c81c1fc86b6497637004a9a3b690ab28398517e53288a6a0096eb56e6f20ec32'
OUT = ROOT / 'outputs/v3-most-backend-2026-12-03'


def startup_evidence():
    path = ROOT / 'outputs/canvas-binding-live-2026-11-19/v1-session/0061.stdout'
    text = path.read_text()
    import re
    process = [x for x in re.findall(r'<Process>(.*?)</Process>', text, re.S)
               if '<Name>/opt/sys/bin/most</Name>' in x]
    environment = next(x for x in re.findall(r'<Environment>(.*?)</Environment>', text, re.S)
                       if '<EnvName>IPC_IP_ADDRESS</EnvName>' in x)
    peer = re.search(r'<Value>(.*?)</Value>', environment).group(1)
    assert process and all('--devmode=client' in x and '--SIPCProtocol=tcp' in x for x in process)
    return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                process_variants=process, environment=environment, peer=peer,
                limit='Captured launch configuration, not a new live process-environment observation.')


def fixture():
    paths = list((ROOT / 'outputs/car-session-consolidated-2026-11-16/bundle/files').glob('*-libsocket.so.3'))
    assert len(paths) == 1
    n = setup('most', [(paths[0], 0x15000000, SOCKET_SHA)])
    n.os_calls = []
    def modeled(name, value):
        def invoke(n):
            n.os_calls.append(dict(name=name, args=[n.u.reg_read(r) for r in
                              (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)]))
            n.ret(value)
        n.custom[n.resolve(name)] = invoke
    for name, value in [('ChannelCreate',31), ('ConnectAttach',41), ('TimerCreate',100),
                        ('TimerSettime',0), ('pthread_self',1), ('pthread_getschedparam',0),
                        ('pthread_setschedparam',0), ('MsgSendPulse',0),
                        ('procmgr_event_notify',0), ('SchedGet',0), ('SchedSet',0),
                        ('pthread_setname_np',0), ('pthread_getname_np',0),
                        ('_ZN13CHBThreadCtrl11startThreadERNS_9IRunnableEbii',201)]:
        modeled(name, value)
    params = n.alloc(0x100)
    n.word(params+8,10); n.word(params+0x1c,1)
    for name in ('_ZN9CHBThread16getCurrentParamsEv', '_ZN9CHBThread10getCurrentEv'):
        modeled(name, params)
    peer = n.alloc(64)
    n.u.mem_write(peer, startup_evidence()['peer'].encode()+b'\0')
    n.custom[n.resolve('getenv')] = lambda n:n.ret(peer if n.string(n.u.reg_read(UC_ARM_REG_R0)) == b'IPC_IP_ADDRESS' else 0)
    def fail(n):
        raise RuntimeError(('native assertion', [hex(n.u.reg_read(r)) for r in
                            (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]))
    for name in ('doCheapAssert','doAssert','doFatalError'): n.custom[n.resolve(name)] = fail
    return n


def block(n, start, end, registers):
    n.u.reg_write(UC_ARM_REG_SP, STOP+0xff000)
    for r, value in registers.items(): n.u.reg_write(r, value)
    n.u.emu_start(start, end, count=2000000)
    assert n.u.reg_read(UC_ARM_REG_PC) == end


def owner(n):
    base = n.alloc(0x200)
    n.factory = base
    # Actual config/vector constructors, followed by original factory blocks.
    n.call(0x17e2e0,[base+0x24])
    n.call(0x17e494,[base+0x34,base+0x24])
    block(n,0x15f45c,0x15f498,{UC_ARM_REG_R4:base})
    block(n,0x15f4a8,0x15f4dc,{UC_ARM_REG_R4:base,UC_ARM_REG_R10:base+0x24,UC_ARM_REG_R8:0})
    block(n,0x15f5a0,0x15f5d0,{UC_ARM_REG_R4:base})
    n.call(0x17ed7c,[n.w(base+0xa0)])
    n.call(0x17e66c,[n.w(base+0x9c),n.w(base+0xa0)])
    assert n.w(base) == 0x1a6c38 and n.w(n.w(base)+0xac) == 0x15ee30
    allocated = []
    def enter(n): allocated.append(n.u.reg_read(UC_ARM_REG_R0))
    n.custom[0x183ea0] = enter
    writes = []
    def watch(u, access, address, size, value, user):
        if allocated and address in (allocated[0]+0x28,allocated[0]+0x730):
            writes.append(dict(pc=hex(u.reg_read(UC_ARM_REG_PC)),offset=hex(address-allocated[0]),value=value))
    n.u.hook_add(UC_HOOK_MEM_WRITE,watch,begin=0x40000000,end=0x40ffffff)
    parent = n.call(n.w(n.w(base)+0xac),[base])
    assert parent == allocated[0]
    sipc = n.w(parent+0x1ae8)
    assert n.w(parent) == 0x1af740 and n.w(parent+0x718) == 0x1b6db8
    assert n.w(parent+0x28) == n.w(parent+0x730) == 0
    assert sipc and n.w(sipc) == 0x1b0480 and n.w(parent+0x660) == sipc
    assert n.w(n.w(sipc)+8) == 0x186700
    assert n.w(sipc+8) == 1 and bytes(n.u.mem_read(sipc+4,1)) == b'\0'
    return parent, sipc, dict(factory_vtable='0x1a6c38',factory_slot='0xac',
            factory='0x15ee30',constructor='0x183ea0',packetizer_offset='0x718',
            packetizer_backend_parent_offset='0x730',packetizer_backend_writes=writes,
            socketipc_constructor='0x18591c',socketipc_vtable='0x1b0480',
            send_slot='0x8',send='0x186700',queue='0x18664c',
            configuration_blocks=['0x15f45c..0x15f498','0x15f4a8..0x15f4dc','0x15f5a0..0x15f5d0'],
            mode='client',protocol='TCP',subnet='0x1000',
            limit='Native factory fragments and full owner constructor, with modeled OS facilities. No full process boot.')


def endpoint():
    n = fixture(); parent,sipc,description = owner(n); observed = {}
    n.custom[n.resolve('socket')] = lambda n:n.ret(77)
    n.custom[n.resolve('setsockopt')] = lambda n:n.ret(0)
    def connect(n):
        p = n.u.reg_read(UC_ARM_REG_R1)
        raw = bytes(n.u.mem_read(p,n.u.reg_read(UC_ARM_REG_R2)))
        observed.update(sockaddr_hex=raw.hex(),family=raw[1],port=int.from_bytes(raw[2:4],'big'),
                        address=str(ipaddress.IPv4Address(raw[4:8])),boundary='connect; stopped before I/O')
        n.u.emu_stop()
    n.custom[n.resolve('connect')] = connect
    try: n.call(0x185fd8,[sipc+0x18])
    except AssertionError:
        assert observed, 'Unexpected native instruction limit'
    assert observed['address'] == startup_evidence()['peer'] and observed['port'] == 5555
    return observed


def requests():
    # Reuse the completed native creation result as input, not as new evidence.
    p = ROOT / 'outputs/v3-most-native-2026-12-03/native-report.json'
    saved = json.loads(p.read_text())
    row = next(x for x in saved['creation'] if x['transmission_override'] == 'factory_create_block')
    return row['requests'], dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def input_message(n, data):
    p = n.alloc(32)
    n.call(n.symbol('_ZN13DSYSMOSTTypes11MessageTypeC1Ev'),[p])
    n.u.mem_write(p,struct.pack('<IIIHHBBHBBHI',data['transmission'],data['variant'],data['control'],
                  data['destination'],data['source'],data['fblock'],data['instance'],data['function'],
                  data['operation'],0,0,data['client_id']))
    body = bytes.fromhex(data['body'])
    n.call(n.symbol('_ZN9CHBBufferC1Ej'),[p+0x1c,len(body)])
    if body:n.u.mem_write(n.w(n.w(p+0x1c)+8),body)
    return p


def packet_output():
    n = fixture(); parent,sipc,description = owner(n)
    request_rows, provenance = requests()
    visited = []
    for pc in [0x198740,0x186700,0x18664c,0x1856bc,0x1867d8,0x186a20,0x19440c]:
        n.custom[pc] = lambda n,pc=pc:visited.append(hex(pc))
    for row in request_rows:n.call(0x1982e8,[parent+0x650,input_message(n,row)])
    assert (n.w(sipc+0x48)-n.w(sipc+0x44))//4 == 2
    # Model an already supplied OS descriptor only for packet construction.
    # The endpoint test above never establishes a real connection.
    n.call(0x185750,[sipc,77])
    tx = n.w(sipc+0xc)
    assert n.w(tx) == 0x1b0ed8
    event = n.alloc(32);n.word(event+4,n.w(sipc+0x64))
    observed = []
    def writev(n):
        p = n.u.reg_read(UC_ARM_REG_R1);count=n.u.reg_read(UC_ARM_REG_R2)
        chunks = [bytes(n.u.mem_read(n.w(p+8*i),n.w(p+8*i+4))) for i in range(count)]
        observed.append(dict(fd=n.u.reg_read(UC_ARM_REG_R0),iov_count=count,
                             iov_hex=[x.hex() for x in chunks],length=sum(map(len,chunks)),
                             hex=b''.join(chunks).hex()))
        n.u.emu_stop()
    n.custom[n.resolve('writev')] = writev
    try:n.call(0x1867d8,[tx,event])
    except AssertionError:assert observed, 'Unexpected native instruction limit'
    assert len(observed) == 1 and observed[0]['iov_count'] == 8
    assert '0x19440c' not in visited
    chunks = list(map(bytes.fromhex,observed[0]['iov_hex']))
    for i,row in enumerate(request_rows):
        length,header,body,padding = chunks[i*4:i*4+4]
        assert int.from_bytes(length,'little') == 28+len(body)
        assert len(header) == 28 and int.from_bytes(header[:4],'little') == 4
        assert int.from_bytes(header[8:12],'little') == row['control']
        assert body.hex() == row['body'] and padding == bytes((-len(body))%4)
    assert n.w(parent+0x28) == n.w(parent+0x730) == 0
    return dict(owner=description,input_provenance=provenance,input_requests=request_rows,
                visited=visited,output=observed,os_fixtures=n.os_calls,
                inputs=[{k:x[k] for k in ('path','sha256','bias')} for x in n.images],
                limit='Native SocketIPC envelope at writev, not final MOST physical framing. No connected peer, receiver ACK, rendered pixels or shutdown completion is claimed.')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=OUT/'backend-report.json')
    args=parser.parse_args()
    result=dict(scope='Offline native sender to first external I/O boundary',startup=startup_evidence(),
                endpoint=endpoint(),packet_output=packet_output(),passed=True,
                vehicle_access=False,receiver_acceptance_test=False)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(passed=True,report=str(args.out),boundary='writev',
                         bytes=result['packet_output']['output'][0]['length'])))

if __name__ == '__main__':main()
