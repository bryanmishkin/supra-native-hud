"""Validate a live emulator namespace snapshot with the original native lookup.

The paired observer only reads memory. This separate CPU fixture maps the captured
owner, buckets and records, and calls the original bounded name lookup for each
occupied entry. No server, object admission or program loading is modeled.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from PIL import Image
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

OS_SHA = '39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
OWNER = 0x40B03E08
POOL = 0x408F3BE0


def audit(workspace, run):
    scene = run/'scene'
    snapshot = json.loads((scene/'namespace-snapshot.json').read_text())
    assert snapshot['detached'] and snapshot['pc'] == '0x19c588'
    assert not json.loads((scene/'combined-report.json').read_text())['errors']
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    u.mem_map(0x40800000, 0x200000)
    u.mem_map(0x40B00000, 0x10000)
    u.mem_map(0x41040000, 0x10000)
    u.mem_map(0x50000000, 0x20000)
    original = workspace/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-40800000.bin'
    data = original.read_bytes()
    assert hashlib.sha256(data).hexdigest() == OS_SHA
    u.mem_write(0x40800000, data)
    for read in snapshot['reads']:
        raw = (scene/(read['label']+'.bin')).read_bytes()
        assert len(raw) == read['bytes'] and hashlib.sha256(raw).hexdigest() == read['sha256']
        if not read['label'].endswith('-descriptor'):
            u.mem_write(int(read['address'], 16), raw)
    buckets = struct.unpack('<1024I', (scene/'resource-hash-buckets.bin').read_bytes())
    records = (scene/'resource-records.bin').read_bytes()
    occupied = {}
    for bucket, index in enumerate(buckets):
        seen = set()
        while index != 500:
            assert 0 <= index < 500 and index not in seen and index not in occupied
            seen.add(index)
            row = records[index*300:(index+1)*300]
            assert b'\0' in row[:256]
            name = row[:256].split(b'\0', 1)[0].decode('ascii')
            assert name
            descriptor, flags, nxt = struct.unpack_from('<3I', row, 0x120)
            entry = dict(slot=index, bucket=bucket, name=name, record=hex(POOL+index*300),
                         descriptor=hex(descriptor), flags=hex(flags), next=nxt)
            if descriptor:
                entry['descriptor_words'] = [hex(x) for x in struct.unpack('<4I',
                    (scene/f'resource-{index:03d}-descriptor.bin').read_bytes())]
            occupied[index] = entry
            index = nxt
    assert sorted(occupied) == snapshot['active_slots']
    writes = []

    def written(cpu, access, address, size, value, user):
        assert 0x50000000 <= address < address+size <= 0x50020000, hex(address)
        writes.append((address, size))

    u.hook_add(UC_HOOK_MEM_WRITE, written)

    initial_context = u.context_save()

    def lookup(name):
        u.context_restore(initial_context)
        u.mem_write(0x50001000, name.encode()+b'\0')
        u.mem_write(0x50002000, struct.pack('<2I', 0xffffffff, 0xffffffff))
        for reg, value in [(UC_ARM_REG_R0, OWNER), (UC_ARM_REG_R1, 0x50001000),
                           (UC_ARM_REG_R2, 0x50002000), (UC_ARM_REG_R3, 0x50002004),
                           (UC_ARM_REG_SP, 0x5001F000), (UC_ARM_REG_LR, 0x50000001)]:
            u.reg_write(reg, value)
        u.emu_start(0x4080025F, 0x50000000, count=100000)
        assert u.reg_read(UC_ARM_REG_PC) == 0x50000000
        return u.reg_read(UC_ARM_REG_R0), struct.unpack('<2I', u.mem_read(0x50002000, 8))

    for entry in occupied.values():
        pointer, (_, bucket) = lookup(entry['name'])
        assert pointer == int(entry['record'], 16) and bucket == entry['bucket'], (entry, hex(pointer), bucket)
        entry['native_lookup_exact'] = True
    probes = []
    for name in ('loader_pages', '__ghs_VFSClientConnection', '__LoaderConnection'):
        pointer, (_, bucket) = lookup(name)
        probes.append(dict(name=name, native_record=hex(pointer), bucket=bucket,
                           present=pointer != 0))
    assert bytes(u.mem_read(POOL, len(records))) == records
    display = {}
    for name in ('hud', 'cluster'):
        before = Image.open(scene/f'baseline-{name}.png').convert('RGB')
        after = Image.open(scene/f'final-cleared-{name}.png').convert('RGB')
        assert before.size == after.size and before.tobytes() == after.tobytes()
        display[name] = dict(size=list(before.size), changed_pixels=0)
    identities = json.loads((run/'originals.json').read_text())
    for item in identities:
        for base in (workspace/'outputs/hud-full-emulator-008/supra-mid', run/'work/supra-mid'):
            with (base/item['name']).open('rb') as f:
                assert hashlib.file_digest(f, 'sha256').hexdigest() == item['sha256']
    result = dict(passed=True, scope=__doc__, original_os_sha256=OS_SHA,
        snapshot_sha256=hashlib.sha256((scene/'namespace-snapshot.json').read_bytes()).hexdigest(),
        occupied_records=[occupied[k] for k in sorted(occupied)], name_probes=probes,
        native_lookup='0x4080025e', native_hash='0x4080023c', modeled_native_boundaries=[],
        writes_only_fixture_scratch=True, native_write_count=len(writes),
        source_tables_unchanged=True, display_cleanup=display, protected_inputs=identities,
        limits=['A single initialized emulator namespace, not complete physical or transient service coverage.',
                'No network request, server execution, permission check, executable load or renderer callback registration occurs.',
                'The established emulator kernel compatibility adaptations remain; no new image patches are introduced.'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.workspace.resolve(), args.run.resolve())
    with args.output.open('x') as f:
        f.write(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: result[k] for k in ('passed', 'occupied_records', 'name_probes', 'display_cleanup')}, indent=2))
