#!/usr/bin/env python3
"""Native MOST service admission/routing, with disclosed offline boundaries.

Runs the retained, hash-pinned ARM service and library constructors, factory,
request dispatcher, client maps and reply router. Inputs begin at decoded CHB
request/MessageType boundaries. External event-queue delivery is recorded, not
executed. No vehicle I/O, full HU boot, native DSI socket or timing claim.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent/'v3_most_20261203'))
from backend import fixture, input_message
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3


class Service:
    def __init__(self):
        self.n = n = fixture()
        self.events = []
        self.components = []
        self.tx = []
        # Logging and OS wake boundaries only; never replace an admission,
        # owner lookup, request handler, assertion or service vtable entry.
        n.custom[n.resolve('SyncCondvarSignal_r')] = lambda n:n.ret()
        n.custom[n.resolve('_ZN16CHBTraceScopeDefC1EPKcS1_')] = lambda n:n.ret()
        for name, address in n.exports.items():
            if 'HBSyslog' in name and ('logMsg' in name or 'flush' in name):
                n.custom[address] = lambda n:n.ret()
        # Real .init_array entries: invalid addresses and distinct TLS keys.
        # Omitting these produced retained assertion failures in the probes.
        for address in (0x130a9a18, 0x130adf80, 0x130a7428, 0x130ab38c, 0x130b48f4):
            n.call(address)
        n.call(0x11bed8)  # Exact executable's thirteen component registry rows.
        # Single emulated framework thread, context 0 from the retained table.
        n.custom[n.symbol('_ZN9CHBThread16currentContextIDEv')] = lambda n:n.ret(0)
        dispatcher = n.alloc(0x200)
        self.call('_ZN13CHBDispatcherC1Ev', [dispatcher])
        itc = n.symbol('_ZN18CHBInterThreadComm9sInstanceE')
        self.call('_ZN18CHBInterThreadCommC1Ev', [itc])
        self.call('_ZN18CHBInterThreadComm5setUpEj', [1])
        assert self.call('_ZN18CHBInterThreadComm18registerDispatcherEtR13CHBDispatcher', [itc,0,dispatcher]) == 1
        manager, timer = n.alloc(0x40), n.alloc(0x40)
        self.call('_ZN15CHBTimerManagerC1ER13CHBDispatcherRN7HBTimer14SHBTimerServerE', [manager,dispatcher,timer])
        self.call('_ZN15CHBTimerManager10setCurrentEPS_', [manager])
        registry, mux, address, proxy = n.alloc(32), n.alloc(0x100), n.alloc(8), n.alloc(0x100)
        self.call('_ZN20CHBComponentRegistryC1EPKNS_8CHBEntryEi', [registry,n.w(0x11c200),13])
        self.call('_ZN11CHBProxyMuxC1ERK20CHBComponentRegistryPKN13HBApplication12SHBDSIConfigE', [proxy,registry,0])
        self.call('_ZN11CHBProxyMux10setCurrentERS_', [proxy])
        self.call('_ZN19CHBComponentAddressC1Eti', [address,0,0])
        def component(n):
            name = n.string(n.u.reg_read(UC_ARM_REG_R1)).decode()
            owner = n.u.reg_read(UC_ARM_REG_R2)
            self.components.append(dict(name=name, owner=owner))
            if name == 'DSYSMOSTServer': self.server = owner
        n.custom[n.symbol('_ZN15CHBComponentMux17registerComponentEPKcR20IHBComponentConsumer')] = component
        self.call('_ZN15CHBComponentMuxC1EPKPFP12CHBComponentvEiRK19CHBComponentAddressRK20CHBComponentRegistryPKN13HBApplication12SHBDSIConfigE',
                  [mux,n.w(0x11d7c4),10,address], [registry,0])
        n.call(0x130ab518, [mux])  # Native thread-local mux publication.
        self.call('_ZN15CHBComponentMux6loadIdEi', [mux,5])
        assert n.w(self.server) == 0x19c130
        assert n.w(self.server+0x1b0) == 0x19c270
        assert n.w(0x19c270+8) == 0x130c0c
        # Native routing completes before this OS/event-queue boundary.
        n.custom[n.symbol('_ZN18CHBInterThreadComm9sendEventER8CHBEventjb')] = self.queue
        def tx(n):
            self.tx.append(self.message(n.u.reg_read(UC_ARM_REG_R1)))
        n.custom[n.symbol('_ZN15CGMOSTTXMessageC1ERKN13DSYSMOSTTypes11MessageTypeE')] = tx

    def call(self, name, args=(), stack=()):
        return self.n.call(self.n.symbol(name), args, stack)

    def message(self, pointer):
        n = self.n
        fields = struct.unpack('<IIIHHBBHBBHI', n.u.mem_read(pointer,28))
        buf = n.w(pointer+28)
        size = self.call_size(buf)
        body = bytes(n.u.mem_read(n.w(buf+8),size)) if size else b''
        return dict(transmission=fields[0], variant=fields[1], control=fields[2],
                    destination=fields[3], source=fields[4], fblock=fields[5], instance=fields[6],
                    function=fields[7], operation=fields[8], client_id=fields[11], body=body.hex())

    def call_size(self, buffer):
        # CHBBuffer shared block layout is pinned by its native constructor;
        # its length field is read, never guessed from a packet boundary.
        return self.n.w(buffer+4) if buffer else 0

    def queue(self, n):
        p = n.u.reg_read(UC_ARM_REG_R1)
        kind = n.w(p+0x40)
        row = dict(context=n.u.reg_read(UC_ARM_REG_R2), proxy=n.w(p+0x18), kind=kind)
        if kind == 0x80000000:
            row.update(client_id=n.w(p+0x50), logical_address=int.from_bytes(n.u.mem_read(p+0x54,2),'little'))
        if kind == 0x80000001: row['message'] = self.message(p+0x50)
        self.events.append(row)
        n.ret(1)  # Modeled successful delivery enqueue; no target client runs.

    def info(self, index):
        n = self.n
        proxy, component, info = n.alloc(8), n.alloc(8), n.alloc(16)
        self.call('_ZN15CHBProxyAddressC1Eti', [proxy,0x8001+index,10+index])
        self.call('_ZN19CHBComponentAddressC1Eti', [component,0,5])
        self.call('_ZN19CHBServiceProxyInfoC1ERK15CHBProxyAddressRK19CHBComponentAddress', [info,proxy,component])
        return info

    def event(self, index, method, session=0):
        n = self.n
        p = n.alloc(0x100)
        self.call('_ZN27CDSYSMOSTServerRequestEventC1ERK19CHBServiceProxyInfoN14DSYSMOSTServer12UpdateIdEnumE', [p,self.info(index),method])
        n.word(p+0x38, session)
        n.word(p+0x40, method)
        return p

    def dispatch(self, event):
        self.call('_ZN19CDSYSMOSTServerStub12processEventERK27CDSYSMOSTServerRequestEvent', [self.server,event])

    def register(self, index, label):
        n = self.n
        event = self.event(index,15,index+1)
        text = n.alloc(len(label)+1); n.u.mem_write(text,label.encode()+b'\0')
        n.word(event+0x44,4)
        self.call('_ZN9CHBStringC1EPKc', [event+0x50,text])
        before = len(self.events)
        self.dispatch(event)
        response, = self.events[before:]
        assert response['kind'] == 0x80000000 and response['context'] == 0x8001+index
        assert response['client_id'] != 0xffffffff
        return response

    def controllers(self, index, client_id, keys):
        n = self.n
        p = self.event(index,1)
        n.word(p+0x44,0x20); n.word(p+0x50,client_id)
        self.call('_ZN9THBVectorItEC1Ei',[p+0x58,len(keys)])
        value = n.alloc(16)
        for i,key in enumerate(keys):
            n.word(value,key)
            self.call('_ZN9THBVectorItE6insertEiRKt',[p+0x58,i,value])
        self.dispatch(p)

    def owners(self):
        n = self.n
        result = {}
        for p in range(n.w(self.server+0x114),n.w(self.server+0x118),8):
            owner = n.w(p+4)
            keys = [int.from_bytes(n.u.mem_read(q,2),'little')
                    for q in range(n.w(owner+0x2c),n.w(owner+0x30),8)]
            result[n.w(p)] = dict(pointer=owner, keys=keys)
        return result

    def subscribe(self, index):
        n = self.n; event = n.alloc(0x100)
        self.call('_ZN22CHBServiceRequestEventC1ERK19CHBServiceProxyInfoN10HBServices11RequestTypeEjj',
                  [event,self.info(index),0x101,0x80000001],[0])
        self.call('_ZN19CDSYSMOSTServerStub12processEventERK22CHBServiceRequestEvent',[self.server,event])

    def receive(self, destination, function, body, source=0x5000, fblock=5, instance=0):
        n = self.n; start = len(self.events)
        message = dict(transmission=0,variant=2,control=0,destination=destination,source=source,
                       fblock=fblock,instance=instance,function=function,operation=12,client_id=0,body=body)
        p = input_message(n,message)
        n.call(n.w(n.w(self.server+0x1b0)+8),[self.server+0x1b0,p])
        emitted = self.events[start:]
        for row in emitted:
            if row['kind'] == 0x80000001: assert row['message'] == message
        return emitted

    def send(self, index, client_id, logical_address, function):
        n = self.n; event = self.event(index,2)
        n.word(event+0x44,0x28); n.word(event+0x50,client_id)
        p = input_message(n,dict(transmission=0,variant=1,control=0,destination=0x5000,
            source=logical_address,fblock=5,instance=0,function=function,operation=1,client_id=0,body=''))
        self.call('_ZN13DSYSMOSTTypes11MessageTypeC1Ev',[event+0x58])
        self.call('_ZN13DSYSMOSTTypes11MessageTypeaSERKS0_',[event+0x58,p])
        before = len(self.tx); self.dispatch(event)
        return self.tx[before:]


def run():
    s = Service(); n = s.n
    rpm = s.register(0,'SupraFactoryRpm')
    optional = s.register(1,'SupraFactoryDiagnostics')
    assert rpm['client_id'] != optional['client_id']
    assert rpm['logical_address'] != optional['logical_address']
    s.controllers(0,rpm['client_id'],[0x0500])
    s.controllers(1,optional['client_id'],[0x0500,0x06f0])
    owners = s.owners()
    assert owners[rpm['client_id']]['keys'] == [0x0500]
    assert owners[optional['client_id']]['keys'] == [0x0500,0x06f0]
    s.controllers(1,optional['client_id'],[0x0500,0x06f0])
    assert s.owners() == owners
    s.controllers(2,0xeeee,[0x0500])
    assert s.owners() == owners
    s.subscribe(0); s.subscribe(1)
    corpus = []
    for label, dst, function, body in (
        ('rpm',rpm['logical_address'],0xcd0,'3e80'),
        ('helper-rpm-must-not-feed-main',optional['logical_address'],0xcd0,'7d00'),
        ('units',optional['logical_address'],0xc1f,'000000000000000000020200'),
        ('scales',optional['logical_address'],0xc7a,'0405000000000000'),
        ('percent',optional['logical_address'],0xc7b,'5054')):
        output = s.receive(dst,function,body)
        assert {x['context'] for x in output} == {0x8001,0x8002}
        corpus.append(dict(case=label,events=output))
    # Reuse the project's allowlisted read-response control. Provider and
    # payload are disclosed fixtures, not a newly sampled ECU response.
    diagnostic=s.receive(optional['logical_address'],0x50,'f06371010f0b12000462594084',
                         source=0x1002,fblock=6,instance=0xf0)
    assert {x['context'] for x in diagnostic} == {0x8001,0x8002}
    corpus.append(dict(case='diagnostic-read-fixture',events=diagnostic))
    assert not s.receive(0x2eee,0xcd0,'3e80')
    for _ in range(16):
        for index, client, function in ((0,rpm,0xcd0),(1,optional,0xc7b)):
            tx = s.send(index,client['client_id'],client['logical_address'],function)
            # The actual service rewrites source to this fixture's subnet
            # address and carries the registered owner in client_id. Do not
            # misreport the client's logical address as downstream wire source.
            assert len(tx)==1 and tx[0]['source']==0x2000 and tx[0]['function']==function
            assert tx[0]['client_id']==client['client_id']
    # Exercise each registered owner's normal lifecycle. This decoded-handler
    # fixture omits the preceding connection validation and is not an audit of
    # transport authorization. The over-scoped negative control is retained
    # privately, not used to claim a protection at this inner boundary.
    s.dispatch(s.event(1,16,2))
    assert s.owners()=={rpm['client_id']:owners[rpm['client_id']]}
    assert not s.receive(optional['logical_address'],0xc7b,'5054')
    assert s.receive(rpm['logical_address'],0xcd0,'3e80')
    assert len(s.send(0,rpm['client_id'],rpm['logical_address'],0xcd0))==1
    s.dispatch(s.event(0,16,1))
    assert not s.owners()
    assert not s.receive(rpm['logical_address'],0xcd0,'3e80')
    return dict(passed=True,images=[{k:v for k,v in im.items() if k in ('path','sha256','bias')} for im in n.images],
        clients=[rpm,optional], owners_after_registration=owners, corpus=corpus,
        native_tx_messages=len(s.tx), native_tx_records=s.tx, both_owners_removed=True, late_owned_replies_dropped=True,
        component_registry_rows=13, factory='native table / loadId(5) / real MOST subsystem and service constructors',
        context='Native default configuration assigns subnet 0x2000; addresses are returned, not hardcoded as installed identities',
        routing='Decoded native router preserves message destination; this subscription fixture fans notifications to both external proxy queues',
        boundaries=['Pinned original ARM code; native admission/assertions untouched',
                    'Single framework context; modeled OS allocation/thread/timer/log facilities',
                    'Decoded request/MessageType inputs; not raw DSI transport or production client startup',
                    'External event enqueue modeled successful; no native client receive process',
                    'Outgoing native CGMOSTTXMessage construction, not a provider reply or connected device',
                    'Explicit unregister tested; process-death/disconnect and pending diagnostic drain not established',
                    'No concurrent service scheduling, physical refresh/latency, target fork/exec or vehicle test'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'verifier-source.py').write_bytes(Path(__file__).read_bytes())
    try:
        report=run()
        (a.out/'native-report.json').write_text(json.dumps(report,indent=2)+'\n')
        for im in report['images']:assert hashlib.sha256(Path(im['path']).read_bytes()).hexdigest()==im['sha256']
        print(json.dumps(dict(passed=True,native_tx_messages=report['native_tx_messages'],clients=report['clients'],report=str(a.out/'native-report.json'))))
    except Exception as e:
        import traceback
        (a.out/'failure.json').write_text(json.dumps(dict(error=str(e),traceback=traceback.format_exc()),indent=2)+'\n')
        raise
