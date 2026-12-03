"""Native client-mode central-registry decoding, with explicit offline inputs.

Executes the real dispatcher, shadow owner and provider. The saved observer
snapshot is re-encoded into the decoded four-byte record format; it is not a
captured original NetworkMaster packet. No endpoint is advertised to a vehicle.
"""
import argparse
import hashlib
import json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R4, UC_ARM_REG_R5
from backend import fixture, owner, input_message, block, OUT
from native_chb import ROOT
from elf_audit import View


def context():
    n = fixture()
    owner(n)
    n.signals = 0
    def signal(n):
        n.signals += 1
        n.ret(0)
    n.custom[n.resolve('SyncCondvarSignal_r')] = signal
    # Existing single-thread fixture setting; does not alter receiver inputs.
    n.word(0x130d9db0+0xc, 3)
    dispatcher, manager, server = n.alloc(0x200), n.alloc(0x40), n.alloc(0x40)
    n.call(n.symbol('_ZN13CHBDispatcherC1Ev'), [dispatcher])
    n.call(n.symbol('_ZN15CHBTimerManagerC1ER13CHBDispatcherRN7HBTimer14SHBTimerServerE'),
           [manager, dispatcher, server])
    n.call(n.symbol('_ZN15CHBTimerManager10setCurrentEPS_'), [manager])
    model = n.alloc(0x800)
    n.word(model+0x10c, n.factory)
    n.call(0x143868, [model+0x11c, n.factory, model])
    provider = model+0x1a0
    n.call(0x15a74c, [provider, model])
    n.call(0x13a944, [model+0x4f0, model, provider])
    # Actual client-branch allocation, constructor and both owner assignments.
    # The enclosing model lifecycle is not run; its empty pre-state is supplied.
    block(n, 0x126710, 0x126740, {UC_ARM_REG_R4:model, UC_ARM_REG_R5:provider})
    shadow = n.w(model+0x4fc)
    assert shadow == n.w(model+0x4e8) and n.w(shadow) == 0x19ec30
    assert n.w(model+0x4f0) == 0x19fef0
    assert n.w(0x19fef0+0xc) == 0x13a0c8
    n.visited = []
    for pc in (0x13a0c8, 0x139dac, 0x1374b4, 0x1369d0, 0x136910,
               0x136630, 0x15a6dc, 0x158b2c, 0x157768, 0x154b60):
        n.custom[pc] = lambda n, pc=pc:n.visited.append(hex(pc))
    return n, model, provider


def records(n, provider):
    registry = provider+0x2c
    start, end = n.w(registry+4), n.w(registry+8)
    assert end >= start and (end-start) % 16 == 0
    return [dict(key=int.from_bytes(n.u.mem_read(p+4, 2), 'little'),
                 address=int.from_bytes(n.u.mem_read(p+6, 2), 'little'))
            for p in range(start, end, 16)]


def payload(rows):
    return b''.join(x['address'].to_bytes(2, 'big')+x['key'].to_bytes(2, 'big') for x in rows)


def receive(n, model, provider, body):
    message_data = dict(transmission=0, variant=0, control=0, destination=0x1000,
                        source=0x1001, fblock=2, instance=0, function=0xa01,
                        operation=12, client_id=0, body=body.hex())
    native_input = input_message(n, message_data)
    message = n.alloc(40)
    n.u.mem_write(message+8, bytes(n.u.mem_read(native_input, 32)))
    n.visited.clear()
    n.call(n.w(n.w(model+0x4f0)+0xc), [model+0x4f0, message])
    return dict(input=message_data, visited=list(n.visited), registry=records(n, provider))


def run():
    n, model, provider = context()
    rows = [dict(address=0x160, key=0x8200), dict(address=0x170, key=0x8101)]
    first = receive(n, model, provider, payload(rows))
    assert sorted(first['registry'], key=lambda x:x['key']) == sorted(rows, key=lambda x:x['key'])
    assert all(hex(a) in first['visited'] for a in (0x136630, 0x158b2c, 0x157768, 0x154b60))
    second = receive(n, model, provider, payload(rows))
    assert sorted(second['registry'], key=lambda x:x['key']) == sorted(rows, key=lambda x:x['key'])
    malformed = receive(n, model, provider, b'\x01\x60\x82')
    assert malformed['registry'] == second['registry'] and '0x158b2c' not in malformed['visited']
    empty = receive(n, model, provider, b'')
    assert empty['registry'] == second['registry'] and '0x158b2c' not in empty['visited']
    signal_count = n.signals
    source = ROOT/'outputs/most-canvas-live-2026-11-19/most-baseline/observer.stdout'
    captured = next(json.loads(line) for line in source.read_text().splitlines() if line.startswith('{"schema":2'))
    assert len(captured['snapshots']) == 1
    observed = captured['snapshots'][0]
    assert len(observed) == 112 and not any(x['key']>>8 in (0x81, 0x82) for x in observed)
    n, model, provider = context()
    replay = receive(n, model, provider, payload(observed))
    instance_any_handling = n.call(n.w(n.w(n.factory)+0xa4), [n.factory])
    assert instance_any_handling == 1
    filtered = [x for x in observed if x['key']>>8 >= 0xf0 or x['key']&255 == 255]
    expected = sorted([x for x in observed if x not in filtered], key=lambda x:x['key'])
    assert len(filtered) == 1 and filtered[0]['key'] == 0xf001
    assert sorted(replay['registry'], key=lambda x:x['key']) == expected
    assert not any(x['key']>>8 in (0x81, 0x82) for x in replay['registry'])
    view = View(ROOT/'outputs/headunit-capture/offline-analysis/most')
    ranges = [(0x126510, 0x2b8), (0x13a944, 0x78), (0x13a0c8, 0xc0),
              (0x139dac, 0x110), (0x136ad4, 0xa4), (0x1374b4, 0x1bc),
              (0x136630, 0x288), (0x136910, 0xfc), (0x15a6dc, 0x34),
              (0x158b2c, 0x3b0)]
    (OUT/'registry-ingress-blocks.txt').write_text('\n\n'.join(
        '\n'.join(view.dump(a, size)) for a, size in ranges)+'\n')
    return dict(passed=True, source=str(source), source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                factory_client_mode_shadow=True, factory_scope='Native client allocation/binding block, not full model startup',
                dispatcher_constructor='0x13a944', receive_slot='0x19fef0 + 0xc -> 0x13a0c8',
                owner_constructor='0x136ad4', owner_vtable='0x19ec30',
                owner_binding='0x126710..0x126740, model+0x4fc and model+0x4e8',
                ingress='NetworkMaster FBlock 2 / function A01 / operation C; native decoded MessageType input',
                record_format='Big-endian 16-bit destination, 8-bit FBlock, 8-bit instance',
                synthetic_cases=dict(initial=first, repeated_status=second, malformed=malformed, empty=empty),
                saved_snapshot_reconstruction=replay, saved_snapshot_rows=len(observed),
                replay_admitted_rows=len(replay['registry']), native_filtered_rows=filtered,
                filter='Factory getInstAnyHandling = 1 excludes FBlock >= F0; instance FF is excluded independently. This client-status replay is not the complete vehicle registration lifecycle.',
                synchronization_boundary_calls=signal_count+n.signals,
                actual_supra_drawing_destination_found=False, receiver_acceptance=False, vehicle_access=False,
                unexecuted_replacement='Changing an existing destination reaches the model service callback; full service constructor 0x12a128 requires component-registration context. No assertion bypass or replacement success is claimed.',
                cleanup='Malformed/empty status leaves existing rows unchanged; native empty-registry copy test is separate. Fixture disposal only, not process/visual cleanup.',
                accommodations=['Native provider, dispatcher, shadow and timers inside a supplied model layout',
                    'Native factory blocks with prior single-thread OS/TLS/allocation fixtures',
                    'SyncCondvarSignal_r modeled as successful OS notification; no concurrent threads',
                    'Decoded message wrapper supplied; no live socket receive, device or process boot',
                    'Saved observation re-encoded; not original captured registry packet bytes',
                    'Synthetic 81/82 records exercise mechanism only; do not establish a physical provider'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT/'registry-ingress-report.json')
    args = parser.parse_args()
    report = run()
    args.out.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(passed=True, report=str(args.out), saved_snapshot_rows=report['saved_snapshot_rows'],
                         actual_supra_drawing_destination_found=False)))
