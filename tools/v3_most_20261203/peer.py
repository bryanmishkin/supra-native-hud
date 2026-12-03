"""Retained Jacinto NetServices factory/binding in an offline CPU fixture.

The default input is the retained Toyota BTLD version matching the saved Supra
identity. Version matching is not a live hash comparison of the installed binary.
No connection, driver write, ready flag, callback vtable or firmware is supplied
to make the native send succeed. The NAL setter uses a disclosed layout fixture.
"""
import argparse
import hashlib
import json
from pathlib import Path
from native_chb import Native, ROOT
from elf_audit import View

OUT = ROOT / 'outputs/v3-most-backend-2026-12-03'
BASE = OUT / 'supra-jacinto-boot-files/supra-JacintoBoot-0-expanded'
SPECS = [
    ('bin/HUJacintoStage1', 0, '7771e818482a39b3a3207b99230af8fbdcf3d0cb972ea6dbcb1fc3e827f94d4e'),
    ('lib/libcpp-ne.so.4', 0x12000000, '8aaa39992f87c6b9def59e451ea1fc1e12c1da1a88240b97402f3b341cd3e7fc'),
    ('lib/libc.so.3', 0x14000000, '713d86b34f560378d6c69b0fdeb2943993c949fcc6969e1a7036f6954c1104ef'),
]


def fixture():
    return Native(image_specs=[(BASE/name, bias, sha) for name, bias, sha in SPECS])


def run():
    identity_path = ROOT/'outputs/car-baseline-2026-11-30-103955/identity-63-f101.json'
    identity = json.loads(identity_path.read_text())
    btld = next(x for x in identity['inventory']['entries']
                if x['category'] == 'BTLD' and x['id'] == '00001ffd')
    assert btld['version'] == '7.95.1'
    package = OUT/'supra-boot-package/psdzdata/swe/btld/btld_00001ffd.bin.007_095_001'
    with package.open('rb') as handle:
        package_hash = hashlib.file_digest(handle, 'sha256').hexdigest()
    assert package_hash == '448aa95852eb631a3f3531af9b5a94e4cf20666a98e8e9226b25258551964f62'
    n = fixture()
    config = n.alloc(0x100)
    n.call(0x195f98, [config])
    callback_storage = n.alloc(0x100)  # No callback is invoked in these cases.
    obj = n.call(0x447c18, [callback_storage, config])
    assert n.call(0x447c18, [callback_storage, config]) == obj
    vtable = n.w(obj)
    assert vtable == 0x591458
    assert n.w(vtable+0xcc) == 0x445b60 and n.w(vtable+0x28) == 0x4472e8
    assert n.w(n.w(0x447c70)) == obj
    pending = n.w(0x45383c)
    before = bytes(n.u.mem_read(pending, 0x1c))
    assert before[0] == 0
    connect_return = n.call(n.w(vtable+0xcc), [obj, 0x160, 0x82, 0], [0x200, 6])
    after = bytes(n.u.mem_read(pending, 0x1c))
    assert connect_return == 1 and after[0] == 1 and after[4] == 1
    assert after[0x14:0x1b].hex() == '60018200000206'
    assert bytes(n.u.mem_read(obj+4, 1)) == b'\0'
    message = n.alloc(32)
    n.word(message, 4)  # Header-only negative case returns before body access.
    n.custom[0x116c2c] = lambda n: n.ret()  # Trace formatting only.
    send_return = n.call(n.w(vtable+0x28), [obj, message])
    assert send_return == 4 and bytes(n.u.mem_read(obj+4, 1)) == b'\0'
    parent = n.alloc(0x1c00)
    nal_config = n.alloc(0x100)
    n.word(parent+0x42c, nal_config)
    n.call(0x421870, [parent, obj, 0])
    assert n.w(parent+0x28) == obj == n.w(parent+0x730)
    source = BASE/'etc/starter.cfg'
    launch = [line.strip() for line in source.read_text().splitlines()
              if '<Args>--mode=appl' in line and '--activecomponents=onoff,env,most,persistency' in line]
    assert launch and all('--devmode=master' in line for line in launch)
    view = View(BASE/'bin/HUJacintoStage1')
    ranges = [(0x196260, 0x440), (0x421870, 0x140), (0x42346c, 0x1e0),
              (0x445814, 0x1ec), (0x445b60, 0x9c), (0x447c18, 0x5c),
              (0x4472e8, 0x8c8), (0x453714, 0x13c), (0x461c3c, 0x288)]
    (OUT/'supra-jacinto-backend-blocks.txt').write_text('\n\n'.join(
        '\n'.join(view.dump(a, size)) for a, size in ranges)+'\n')
    return dict(passed=True, inputs=[dict(path=str(BASE/name), bias=bias, sha256=sha)
                for name, bias, sha in SPECS],
                class_name='CGNetServicesV2', factory='0x447c18', constructor='0x445814',
                vtable=hex(vtable), connect_slot='0xcc', connect_implementation='0x445b60',
                send_slot='0x28', send_implementation='0x4472e8',
                initialization_call_chain=['0x1962c8 -> 0x42346c', '0x1963b8 -> 0x447c18',
                                           '0x1963c8 -> 0x421870'],
                setter=dict(address='0x421870', backend_parent_offset='0x28',
                            packetizer_offset='0x718', packetizer_backend_offset='0x18',
                            packetizer_parent_offset='0x730', backend_write='0x421880',
                            packetizer_write='0x421974',
                            scope='Real backend and setter; parent/config layout fixture, not full Jacinto NAL boot.'),
                connection=dict(return_value=connect_return, pending_address=hex(pending),
                                before=before.hex(), after=after.hex(),
                                destination='0x160', fblock='0x82', instance=0,
                                function='0x200', operation=6,
                                scope='Fixture destination; native pending request, not a discovered endpoint or hardware ACK.'),
                send=dict(ready_byte=0, return_value=send_return,
                          scope='Native unavailable path; no driver or packet packer execution claimed.'),
                downstream_static=dict(device_class='CGQNXMlbDevice', transmit='0x461c3c',
                                       write_callsite='0x461e34', alternate_submit='0x465a58',
                                       device_configuration=['0x1964b4: /dev/mlb/mod2, channel 6',
                                                             '0x196504: /dev/mlb/mod3, channel 8',
                                                             '0x196624: /dev/mlb/mod4, channel 40'],
                                       scope='Static downstream trace, not executed physical framing.'),
                startup=dict(path=str(source), sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                             launch_lines=launch),
                package_version='007_095_001', installed_version_match=True,
                provenance=dict(saved_identity=str(identity_path),
                                identity_sha256=hashlib.sha256(identity_path.read_bytes()).hexdigest(),
                                btld=btld, package=str(package), package_sha256=package_hash),
                installed_binary_hash_match_verified=False, receiver_acceptance=False,
                vehicle_access=False, accommodations=['Host allocation/non-reclaiming free',
                'One trace formatting call suppressed', 'Callback storage unused in these bounded cases',
                'Native setter parent/config layout fixture'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT/'supra-peer-report.json')
    args = parser.parse_args()
    report = run()
    args.out.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(passed=True, report=str(args.out), backend=report['class_name'],
                         hardware_connection=False, receiver_acceptance=False)))
