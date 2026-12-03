"""Execute captured SocketIPC RX with modeled recv bytes and explicit scheduling.

Never opens a socket. The OS read result is modeled; framing/MessageType creation
and receive queue operations run from the unchanged captured executable. The
model dispatcher is a separate fixture invocation, not an asserted automatic
NAL-to-model subscription or complete process boot.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2
from registry_ingress import context, records, payload
from socketipc import encode
from native_chb import ROOT
from elf_audit import View

OUT = ROOT/'outputs/v3-most-rx-2026-12-03'


def execute(raw, chunks, dispatch=False, route=False):
    n, model, provider = context()
    parent=n.w(model+0x11c+0x60); sipc=n.w(parent+0x1ae8)
    assert n.w(sipc)==0x1b0480 and n.w(sipc+0x18+4)==sipc
    pending=list(chunks); reads=[]; native_messages=[]; publications=[]; event_routes=[]
    def recv(n):
        part=pending.pop(0) if pending else b''
        size=n.u.reg_read(UC_ARM_REG_R2)
        assert len(part)<=size
        if part:n.u.mem_write(n.u.reg_read(UC_ARM_REG_R1),part)
        reads.append(len(part));n.ret(len(part))
    def enqueued(n):native_messages.append(n.u.reg_read(UC_ARM_REG_R1))
    n.custom[n.resolve('recv')]=recv
    n.custom[0x185a60]=enqueued
    def publication(n):
        from unicorn.arm_const import UC_ARM_REG_R5
        event=n.u.reg_read(UC_ARM_REG_R5)
        publications.append(dict(vtable=hex(n.w(event)),send=hex(n.w(n.w(event)+12)),
                                 collection_begin=n.w(event+28),collection_end=n.w(event+32)))
    n.custom[0x1834c4]=publication
    def event_route(n):
        obj=n.u.reg_read(UC_ARM_REG_R0);target=n.u.reg_read(UC_ARM_REG_R2)
        count=n.w(obj);table=n.w(obj+4)
        dispatcher=n.w(table+16*target+8) if target<count and table else None
        event_routes.append(dict(owner=hex(obj),destination_thread=target,table_count=count,
                                 table=hex(table),dispatcher=hex(dispatcher) if dispatcher else None))
    n.custom[n.symbol('_ZN18CHBInterThreadComm9sendEventER8CHBEventjb')]=event_route
    n.call(0x185ed0,[sipc+0x18,77])
    assert not pending and b''.join(chunks)==raw
    q=n.alloc(16)
    n.call(0x1834e0,[q,10])
    n.call(0x186710,[sipc,q])
    assert n.w(sipc+0x58)==n.w(sipc+0x54)
    queued=[n.w(p) for p in range(n.w(q+4),n.w(q+8),4)]
    assert queued==native_messages
    decoded=[]; visits=[]; route_rows=[]
    for message in queued:
        size=n.call(n.symbol('_ZNK9CHBBuffer7getSizeEv'),[message+28])
        content=bytes(n.u.mem_read(n.w(n.w(message+28)+8),size)) if size else b''
        decoded.append(dict(header_hex=bytes(n.u.mem_read(message,28)).hex(),payload_hex=content.hex()))
        if dispatch:
            # Use the same real RX-wrapper constructor as NAL184f2c. Scheduling
            # the model call remains explicit, not an automatic subscription.
            wrapper=n.alloc(40)
            n.call(n.symbol('_ZN15CGMOSTRXMessageC1ERKN13DSYSMOSTTypes11MessageTypeE'),[wrapper,message])
            n.visited.clear();n.call(n.w(n.w(model+0x4f0)+12),[model+0x4f0,wrapper])
            visits.append(list(n.visited))
        if route:
            n.visited.clear();n.call(0x1982e8,[parent+0x650,message])
            route_rows.append(dict(visited=list(n.visited),registry=records(n,provider)))
    return dict(read_sizes=reads,native_records=len(decoded),decoded=decoded,
                pending_length_bytes=bytes(n.u.mem_read(sipc+0xa4,1))[0],
                pending_body_bytes=n.w(sipc+0x94),pending_padding_bytes=n.w(sipc+0x98),
                registry=records(n,provider),dispatcher_visits=visits,nal_route=route_rows,
                native_batch_publications=publications,native_event_routes=event_routes,
                instantiated_local_subnet=int.from_bytes(n.u.mem_read(parent+0x65a,2),'little'),
                native_input_hashes=[dict(path=i['path'],sha256=i['sha256']) for i in n.images])


def run():
    OUT.mkdir(exist_ok=True)
    rows=[dict(address=0x160,key=0x8200),dict(address=0x170,key=0x8101)]
    raw=encode(payload(rows),var_tag=2,var_val=0,destination=0x2000)
    cases=[]
    # Every split of prefix, header and payload; coalesced padded messages and EOF.
    for split in range(1,len(raw)):
        result=execute(raw,[raw[:split],raw[split:]])
        assert result['native_records']==1
        exact=(result['decoded'][0]['header_hex']==raw[4:32].hex() and
               result['decoded'][0]['payload_hex']==raw[32:].hex())
        assert exact == (split>=4), (split,result)
        cases.append(dict(case='split',split=split,records=1,exact=exact,
                          discrepancy=None if exact else result['decoded']))
    padded=encode(b'x',tx_type=1,var_tag=2,var_val=19,padding=b'\xaa\xbb\xcc')
    combined=execute(padded+raw,[padded[:4],padded[4:20],padded[20:],raw[:4],raw[4:]])
    assert combined['native_records']==2 and combined['decoded'][0]['payload_hex']=='78'
    coalesced=execute(padded+raw,[padded+raw])
    assert coalesced['decoded']==combined['decoded']
    truncated=execute(raw[:-1],[raw[:-1]])
    assert truncated['native_records']==0 and truncated['pending_body_bytes']==1
    registry=execute(raw,[raw[:4],raw[4:]],dispatch=True)
    assert sorted(registry['registry'],key=lambda x:x['key'])==sorted(rows,key=lambda x:x['key'])
    assert '0x158b2c' in registry['dispatcher_visits'][0]
    # Keep failure of automatic model delivery visible; no invented dispatcher.
    routed=execute(raw,[raw],route=True)
    assert routed['registry']==[] and routed['nal_route'][0]['visited']==[]
    assert routed['instantiated_local_subnet']==0x2000
    assert len(routed['native_batch_publications'])==1
    assert routed['native_batch_publications'][0]['vtable']=='0x1af3d0'
    assert routed['native_event_routes']==[dict(owner='0x130d9d64',destination_thread=0x7fff,
        table_count=0,table='0x0',dispatcher=None)]
    source=ROOT/'outputs/most-canvas-live-2026-11-19/most-baseline/observer.stdout'
    saved=next(json.loads(x) for x in source.read_text().splitlines() if x.startswith('{"schema":2'))
    historic=encode(payload(saved['snapshots'][0]),var_tag=2,destination=0x2000)
    historical=execute(historic,[historic[:7],historic[7:]],dispatch=True)
    assert len(historical['registry'])==111
    assert not any(r['key']>>8 in (0x81,0x82) for r in historical['registry'])
    (OUT/'synthetic-a01.socketipc').write_bytes(raw)
    (OUT/'historical-snapshot-reencoded.socketipc').write_bytes(historic)
    v=View(ROOT/'outputs/headunit-capture/offline-analysis/most')
    ranges=[(0x185140,0x1bc),(0x18591c,0x118),(0x185a60,0x470),(0x185ed0,0xf4),
            (0x186710,0x60),(0x183870,0x9c),(0x196200,0x178),
            (0x184e50,0x1a8),(0x183428,0xb4)]
    (OUT/'native-rx-blocks.txt').write_text('\n\n'.join('\n'.join(v.dump(a,z)) for a,z in ranges)+'\n')
    report=dict(passed=True,synthetic_fragment_splits=cases,fragmented=combined,
        coalesced=coalesced,truncated=truncated,synthetic_registry=registry,
        nal_automatic_delivery_control=routed,historical_snapshot_reencoded=historical,
        historical_source=dict(path=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest()),
        original_recorded_socketipc_bytes_available=False,
        native_split_prefix_discrepancy='Splitting the 4-byte prefix after 1/2/3 bytes produces a shifted decoded header/payload in this bounded original-code fixture. Splits at4..39 match. Not patched or claimed as a vehicle-observed fault; host decoder retains correct original bytes.',
        native_chain=['recv at 185f1c','framer 185ac4','MessageType 185140','queue 185a60',
                      'queue drain 186710 (explicit host scheduling)',
                      'model dispatcher 13a0c8 (separate supplied wrapper/call)',
                      'NetworkMaster shadow 136630','registry 158b2c -> 157768 -> 154b60'],
        remaining_boundary='For actual fixture subnet2000, NAL1982e8 ->196200 ->184e50 creates CGMOSTRXMessage and attempts batch publication(vtable1af3d0, send13fabc -> CHBInternalEvent::send). CHBInterThreadComm::sendEvent at1307c510 sees owner130d9d64 with count0/table0 and destination thread7fff; it returns0 at1307c554. Native registerDispatcher at1307c380 and the model consumer subscription/thread lifecycle are not initialized. Automatic final delivery is not demonstrated. Separate native RX-wrapper construction and model dispatcher scheduling establish parsing/publication, not a booted service.',
        accommodations=['Existing registry_ingress constructor/factory/OS/TLS fixtures',
            'recv supplies synthetic or re-encoded bytes and EOF; descriptor 77 is inert',
            'Thread wakeups modeled; real native queue drained synchronously',
            'Native CGMOSTRXMessage constructor and separately scheduled model dispatcher invocation',
            'No predicate/assertion bypass, no live socket or receiver'],
        invalid_lengths='Observer rejects lengths below28/above65536 before decoding. Native185140 reads header fields before its short-length diagnostic; malformed short records are not fed to native code.',
        cleanup='Each bounded CPU fixture is discarded; no physical or visual cleanup claim',
        actual_drawing_provider=False,receiver_acceptance=False,vehicle_access=False)
    (OUT/'native-rx-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(passed=True,split_cases=len(cases),historical_rows=len(historical['registry']),automatic_model_delivery=False)))
    return report


if __name__=='__main__':run()
