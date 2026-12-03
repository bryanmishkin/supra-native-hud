#!/usr/bin/env python3
"""Read-only Supra008 converter/owner census; reuses saved admission evidence.

No emulator calls, uploads, sockets, state changes or substituted native objects.
Requires private original inputs; writes only the requested JSON evidence file.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v3_destination_20261203'))
from audit_edges import SHA, edges, literals

RAM_BASE = 0xC60000
RAM_SHA = 'c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a'
IMAGE = 'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
RAM = 'outputs/hud-initialized-state-2026-12-01/normal-ram.bin'
PRIOR = {
    'predicates': 'outputs/hud-resource-variant-audit-2026-11-30/native-admission-report.json',
    'binding': 'outputs/hud-application-admission-2026-11-30/report.json',
    'paired_rejection': 'outputs/v3-oabr-graphic-2026-12-03/supra-admission-05/video-result.json',
    'registry': 'outputs/v3-stock-service-registry-2026-12-02/scene/service-state.json',
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def audit(root):
    manifest = []

    def load(path):
        data = (root / path).read_bytes()
        manifest.append(dict(path=path, bytes=len(data), sha256=digest(data)))
        return data

    raw, ram = load(IMAGE), load(RAM)
    assert digest(raw) == SHA and digest(ram) == RAM_SHA
    rom = bytes(0x10000) + raw

    def read(address, size):
        data = ram[address-RAM_BASE:address-RAM_BASE+size] if address >= RAM_BASE else rom[address:address+size]
        assert len(data) == size
        return data

    def word(address):
        return struct.unpack('<I', read(address, 4))[0]

    def typename(vtable):
        address = word(word(vtable+4)+4)
        return read(address, 160).split(b'\0', 1)[0].decode('ascii')

    def instances(vtable):
        needle, pos, found = struct.pack('<I', vtable), 0, []
        while (pos := ram.find(needle, pos)) >= 0:
            if pos % 4 == 0:
                found.append(hex(RAM_BASE + pos))
            pos += 1
        return found

    prior = {key: json.loads(load(path)) for key, path in PRIOR.items()}
    targets = {
        0x2BC4A6, 0x2BC4F8, 0x2BC1FA, 0x1A9BE2, 0x1A9858,
        0x1A8250, 0x1A8FC8, 0x1A9712, 0x2BAF86, 0x2BBB20,
        0x15E1C4, 0x15DAAC, 0x15E848, 0x15DFC0,
    }
    direct = edges(raw, targets)
    stored = literals(raw, targets)

    def sites(target):
        return {int(e['site'], 16) for e in direct if int(e['target'], 16) == target}

    expected = {
        0x2BC4A6: {0x1A9C22}, 0x2BC4F8: {0x2BC4D8}, 0x2BC1FA: {0x2BC514},
        0x1A9BE2: set(), 0x1A9858: {0x1A7742, 0x1A7768},
        0x1A8250: {0x1A762E}, 0x1A8FC8: {0x1A763C},
        0x1A9712: {0x1A829C, 0x1A9014}, 0x2BAF86: {0x1A7662}, 0x2BBB20: {0x1A7670},
        0x15E1C4: {0x1A77FA, 0x1A7844}, 0x15DAAC: {0x1A7806, 0x1A784C},
        0x15E848: set(), 0x15DFC0: set(),
    }
    for target, wanted in expected.items():
        assert sites(target) == wanted, (hex(target), sites(target), wanted)
    assert {(int(e['at'], 16), int(e['value'], 16)) for e in stored} == {
        (0x51ABF0, 0x1A9BE3), (0x51ADC4, 0x1A9BE3), (0x51AF84, 0x1A9BE3),
        (0x502BD4, 0x15E849), (0x502908, 0x15DFC1),
    }

    registry = prior['registry']['service_registry']
    assert registry['count'] == registry['capacity'] == 6
    registered = {int(s['service'], 16): int(s['object'], 16) for s in registry['services']}
    assert (word(0xE9F268), word(0xE9F26C), word(0xE9F270)) == (0x3A50390, 6, 6)
    # This older contiguous RAM dump has zeros in the vector payload. Use the
    # independently saved live read for its members, not invented RAM contents.
    live_vector = next(r for r in prior['registry']['reads'] if r['address'] == '0x3a50390')
    assert [int(v, 16) for v in live_vector['values']] == list(registered.values())

    configs = [
        ('Guidance', 0xB006, 0xE8A7AC, 0x502B80, 0x15E849, 0xF23A84, 0x205471C,
         0x51ABCC, 0x2054818, 0x619CC0, 0x2BB14D, 0x2054A90, 0x61AF38,
         0x2BF07D, 0x2BEEC9, 0x619DE8, [1, 2, 3, 7]),
        ('List', 0xB00E, 0xE75E24, 0x5028B4, 0x15DFC1, 0xF23A78, 0x2054790,
         0x51ADA0, 0x2123790, 0x61A32C, 0x2BBD19, 0x2123A08, 0x61B494,
         0x2C0F17, 0x2C0DF3, 0x61A41C, [1, 3, 7, 10]),
    ]
    owners = []
    for name, sid, server, fvt, wrapper, glob, svc, svt, app, avt, predicate, controller, cvt, allocator, getter, interface, kinds in configs:
        assert registered[sid] == server
        assert word(server+0x88) == fvt and word(fvt+0x54) == wrapper
        assert word(glob) == svc and word(svc) == svt and word(svt+0x24) == 0x1A9BE3
        assert word(svc+0x60) == app and word(app) == avt and word(avt+0x34) == predicate
        assert word(app+0x114) == controller and word(controller) == cvt
        assert word(cvt+0x5C) == allocator and word(cvt+0x44) == getter
        assert word(app+0x274) == interface
        assert instances(svt) == [hex(svc)] and instances(avt) == [hex(app)]
        old = next(a for a in prior['predicates']['applications'] if a['application'] == name+'Application')
        assert old['accepted'] == kinds and old['predicate'] == hex(predicate)
        assert old['vtable'] == hex(avt) and old['predicate_inputs'] == 259 and old['loader_calls'] == []
        assert {'resource_type': 11, 'status': 40} in old['upload_rejections']
        owners.append(dict(
            name=name, service=hex(sid), method=3, server=hex(server),
            framework_vtable=hex(fvt), framework_slot='0x54', wrapper=hex(wrapper),
            callback_global=hex(glob), service_instance=hex(svc), service_vtable=hex(svt),
            service_class=typename(svt), upload_slot='0x24', application=hex(app),
            application_vtable=hex(avt), application_class=typename(avt),
            predicate=hex(predicate), admitted_kinds=kinds, controller=hex(controller),
            controller_vtable=hex(cvt), controller_class=typename(cvt),
            allocation_slot='0x5c', allocator=hex(allocator), generic_lookup=hex(getter),
            interface_instance=hex(app+0x274), interface_vtable=hex(interface),
            type11_admission=False, type11_pool=False, type11_consumer=None,
            type11_destination=None, type11_geometry=None,
            service_connected_in_old_snapshot=read(svc+0x58, 1).hex(),
        ))
    assert word(0x619DE8+0xE4) == 0x3930F1
    assert word(0x61A41C+0xB8) == 0xAEEFA4  # typeinfo boundary, not a function slot
    assert instances(0x51AF60) == []
    assert word(0x51AF60+0x24) == 0x1A9BE3

    aggregates = []
    for obj, app in [(0x23A5B80,0x2054818),(0x242A590,0x2054818),
                     (0x23A5C00,0x2054818),(0x23A5C70,0x2054818),
                     (0x23A5E88,0x2054818),(0x21F22C0,0x2123790),(0x2383AA8,0x2123790)]:
        assert word(obj+4) == app+0x274 and word(obj+8) == app
        vt = word(obj+0xC)
        aggregates.append(dict(object=hex(obj), application=hex(app),
                               interface=hex(app+0x274), vtable=hex(vt), class_name=typename(vt)))

    assert prior['binding']['passed'] and len(prior['binding']['cases']) == 10
    assert len(prior['binding']['binding_cases']) == 2
    assert prior['binding']['image_sha256'] == prior['predicates']['image_sha256'] == SHA
    trial = prior['paired_rejection']
    assert len(trial['transactions']) == 5 and trial['cleanup_ack']
    upload = next(t for t in trial['transactions'] if t['method'] == 3)
    assert (upload['message_type'], upload['rc']) == (0x81, 0x28)
    assert [t['response'] for t in trial['transactions'] if t['method'] == 2] == ['00', '00']

    # Private, bounded instruction contexts retain the basis for manually
    # classified construction, registration, virtual dispatch and pool gates.
    contexts = {}
    regions = {
        'startup': (0x1967F4,0x18), 'manager_constructor': (0x1A75E0,0x120),
        'manager_bind_and_consumers': (0x1A7728,0xC8), 'register_and_withdraw': (0x1A77F0,0x68),
        'guidance_constructor': (0x1A8250,0xAC), 'list_constructor': (0x1A8FC8,0xAC),
        'base_constructor': (0x1A9712,0xB0), 'bind_once': (0x1A9858,0x2E),
        'connected_owner': (0x1A9886,0x42), 'upload_handler': (0x1A9BE2,0x84),
        'guide_registration': (0x15E1C4,0x28), 'list_registration': (0x15DAAC,0x28),
        'guide_wrapper': (0x15E848,0x2E), 'list_wrapper': (0x15DFC0,0x2E),
        'parser_virtual_call': (0x163D28,0x20), 'admission': (0x2B9B26,0x46),
        'allocate_virtual': (0x2B9F60,0x28), 'guide_app_constructor': (0x2BAF86,0x11C),
        'list_app_constructor': (0x2BBB20,0x150), 'guide_predicate': (0x2BB14C,0x14),
        'list_predicate': (0x2BBD18,0x14), 'converter': (0x2BC4A6,0x74),
        'guide_allocator': (0x2BF07C,0x38), 'list_allocator': (0x2C0F16,0x38),
        'guide_lookup': (0x2BEEC8,0x32), 'list_lookup': (0x2C0DF2,0x32),
        'guide_placeholder_ARM': (0x3930F0,0x14),
    }
    for name, (address, size) in regions.items():
        md = Cs(CS_ARCH_ARM, CS_MODE_ARM if name.endswith('_ARM') else CS_MODE_THUMB)
        data = read(address,size)
        contexts[name] = dict(address=hex(address), bytes=size, sha256=digest(data),
                             instructions=[f'{i.address:08x}: {i.mnemonic} {i.op_str}' for i in md.disasm(data,address)])
    return dict(
        passed=True, inputs=manifest, direct_edges=direct, stored_addresses=stored,
        owners=owners, base_service=dict(vtable='0x51af60', class_name=typename(0x51AF60),
            observed_instances=[], constructors='Only the two derived service constructors call 0x1a9712.'),
        aggregate_bindings=aggregates, live_registry=registry,
        snapshot_registry_vector=[hex(word(0x3A50390+i*4)) for i in range(6)],
        registry_provenance='Header and server/owner objects read from old normal RAM; membership from saved independent live registry read. Old vector payload is zero; these are different snapshots.',
        getter_boundary='Guidance +0xe4 is ARM error placeholder 0x3930f0. List interface ends at +0xb8 typeinfo; there is no analogous +0xe4 getter slot.',
        reused_admission=dict(predicate_cases=518, synthetic_application_cases=10,
            synthetic_binding_cases=2, paired_transactions=5, paired_code='0x28',
            before_after_absent=True, cleanup_ack=True, rerun=False),
        contexts=contexts,
        unresolved_edges_in_resolved_ingress_chain=[],
        limits=[
            'Finite exact application-image immediate branch/stored address census, with constructor and saved runtime ownership checks; not whole-program computed-address proof.',
            'Vtable census covers the retained contiguous RAM dump, not every conceivable allocation in every boot configuration.',
            'No transitive closure of post-admission drawing internals is claimed: type11 fails before allocation/conversion for both actual owners.',
            'No vehicle connection, emulator execution, uploads, pixel rendering or cleanup test was performed this turn; prior evidence is reused explicitly.',
        ],
        conclusion='No additional instantiated external owner of this converter is established. Both registered owners exclude type11 and have no type11 allocator. No new candidate qualifies for execution.',
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.root.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: report[k] for k in ['passed','conclusion','reused_admission']},indent=2))


if __name__ == '__main__':
    main()
