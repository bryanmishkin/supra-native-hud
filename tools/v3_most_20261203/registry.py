"""Native OMAP registry adapter -> queued action -> real NAL/packetizer copies.

The device registry and event are supplied inputs, not vehicle discovery. Real
constructors install every executed vtable. Explicit host scheduling executes
the queued action once; no full thread loop, graphics or heap soak is claimed.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from backend import fixture, owner, OUT
from native_chb import ROOT
from elf_audit import View


def run():
    n = fixture()
    owner(n)  # Native configuration factory retained as n.factory.
    model = n.alloc(0x800)  # Data/model fixture, not full component registration.
    adapter = n.alloc(0x100)
    n.call(0x143868, [adapter, n.factory, model])
    assert n.w(adapter+0x28) == model
    parent = n.w(adapter+0x60)
    assert n.w(parent) == 0x1af740 and n.w(n.w(parent)+0xb0) == 0x184c5c
    assert n.w(parent+0x24) == 0x1af9c4 and n.w(n.w(parent+0x24)+8) == 0x183228
    source = model+0x1cc
    n.call(0x194854, [source])
    event = n.alloc(0x30)
    n.word(event+0x1c, 0xc0000004)
    record = n.alloc(16)
    cases = []
    for index, destination in enumerate((0x160, 0x170, None)):
        # Native source-vector clear and insert. Values are explicitly synthetic.
        n.call(0x12bac4, [source])
        if destination is not None:
            n.call(0x153944, [record, 0, 0x8200, destination], [0])
            assert n.call(0x12eddc, [source, record]) == 1
        # Native observer calls real factory-created NAL virtual +b0, which
        # copies the registry into a native action and queues it.
        n.call(0x1417a8, [adapter, event])
        queue = parent+0x19f4
        assert (n.w(queue+8)-n.w(queue+4))//4 == index+1
        action = n.w(n.w(queue+4)+index*4)
        assert n.w(action) == 0x1af3b8 and n.w(n.w(action)+8) == 0x17f780
        n.call(n.w(n.w(action)+8), [action, n.w(parent+0x28), parent+0x650, parent+0x24],
               [parent+0x654, parent+0x718])
        copies = []
        for offset in (0x6bc, 0x734):
            registry = parent+offset
            count = (n.w(registry+8)-n.w(registry+4))//16
            assert count == (0 if destination is None else 1)
            row = dict(parent_offset=hex(offset), count=count)
            if count:
                data = bytes(n.u.mem_read(n.w(registry+4), 16))
                assert int.from_bytes(data[6:8], 'little') == destination
                row['record_hex'] = data.hex()
                # Native lookup is keyed by FBlock/instance, not destination.
                n.u.mem_write(record+6, struct.pack('<H', 0x999))
                assert n.call(0x12b234, [registry, record]) == 0
                n.u.mem_write(record+4, struct.pack('<H', 0x8100))
                assert n.call(0x12b234, [registry, record]) == 0xffffffff
                n.u.mem_write(record+4, struct.pack('<H', 0x8200))
                row['changed_destination_still_matches'] = True
                row['changed_fblock_is_absent'] = True
            copies.append(row)
        cases.append(dict(supplied_destination=destination, action_vtable='0x1af3b8', copies=copies))
    view = View(ROOT/'outputs/headunit-capture/offline-analysis/most')
    ranges = [(0x126b48, 0x128), (0x143868, 0xbc), (0x1417a8, 0x198),
              (0x15a258, 0xc4), (0x159754, 0x1fc), (0x157768, 0x5b8),
              (0x15825c, 0x74), (0x13db28, 0x134), (0x13ee40, 0x4d0),
              (0x139dac, 0x374), (0x13a944, 0x78), (0x12663c, 0x48),
              (0x13d768, 0x3bc), (0x184c5c, 0x34),
              (0x182fe0, 0x20), (0x17f780, 0x2c), (0x183d14, 0xb0),
              (0x183228, 0x160), (0x194838, 0x3c), (0x12b234, 0x60)]
    (OUT/'registry-source-blocks.txt').write_text('\n\n'.join(
        '\n'.join(view.dump(a, size)) for a, size in ranges)+'\n')
    prior_path = ROOT/'outputs/v3-most-native-2026-12-03/contract-audit.json'
    prior = json.loads(prior_path.read_text())
    return dict(passed=True, cases=cases, native_owner_constructor='0x183ea0',
                adapter_constructor='0x143868', adapter_vtable=hex(n.w(adapter)),
                adapter_factory_call='0x1438dc -> factory virtual +0xac',
                observed_event='0xc0000004', observer='0x1417a8',
                queue_method='NAL vtable +0xb0 -> 0x184c5c',
                action_constructor='0x182fe0', action_execute='0x17f780',
                observer_callback='owner+0x24, virtual +8 -> 0x183228 -> 0x183230',
                static_source=dict(model_constructor='0x126b48',
                    message_dispatcher='model+0x4f0; ctor 0x13a944; vptr 0x19fef0; receive slot +0xc -> 0x13a0c8',
                    discovery_owner='0x12666c calls DS ctor 0x13d768; 0x126678 installs DS at model+0x4f8 (dispatcher+8)',
                    netblock_dispatch='0x13a0c8 -> 0x139dac; FBlock 1, function 0 or 0x12 -> 0x13eff8',
                    status_path='0x13eff8: states 1/4/6/5, function 0, operation 0xc -> 0x13ee40',
                    status_decode='0x13eeec..0x13ef14: FBlock/instance byte pairs; excludes FBlock 0..2 and 0x0f',
                    status_complete='0x13efd4 -> 0x13db28; source address header+0x16, instance header+0x19',
                    error_path='operation 0xf -> 0x13dc5c; distinct from positive status',
                    provider_constructor='0x15a74c -> 0x15a258, model+0x1a4',
                    registry='provider+0x28 == model+0x1cc',
                    register_fblock_keys='0x15a604 / 0x15a674 -> 0x159754',
                    discovered_response_forward='0x13dc3c -> 0x15a604',
                    rebuild='0x157768', publish='0x1582c4 -> 0x154b60, event 0xc0000004',
                    limit='Static producer chain. Supplied registry/event are fixtures; no fresh network discovery.'),
                reused_evidence=dict(path=str(prior_path), sha256=hashlib.sha256(prior_path.read_bytes()).hexdigest(),
                    prior_observation=prior['prior_observation'], receiver_scope=prior['receiver_scope']),
                cleanup='Native empty registry update clears both consumer copies; fixture queues retain actions. Not process or visual cleanup.',
                limitation='Full model construction requires unavailable component-registration context; no assertion bypass was used.',
                vehicle_access=False, actual_supra_drawing_destination_found=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT/'registry-report.json')
    args = parser.parse_args()
    report = run()
    args.out.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(passed=True, report=str(args.out), updates=len(report['cases']),
                         actual_supra_drawing_destination_found=False)))
