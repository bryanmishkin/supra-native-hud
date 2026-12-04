"""Bounded original-code service registration and loader comparison.

Supra: execute the GALcore server's named-registration prefix.
Mid: execute the configured dynamic-loader initializer and its task's two
registration prefixes. OS objects, allocation and task scheduling are disclosed
fixtures. No uploaded program, remote admission or physical activation is tested.
"""
import argparse
import hashlib
import json
import mmap
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

OS_SHA = '39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
MID_SHA = '9cd48479fd3f7d008252000c5dcb4b39c5f07f3457b53c2b0a8747cf46b30b7e'
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
STOP = 0x50000000


def word(cpu, address):
    return struct.unpack('<I', cpu.mem_read(address, 4))[0]


def put(cpu, address, value):
    cpu.mem_write(address, struct.pack('<I', value))


def string(cpu, address):
    return bytes(cpu.mem_read(address, 160)).split(b'\0', 1)[0].decode('ascii')


def cpu_image(base, data):
    cpu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    cpu.mem_map(base, 0x400000)
    cpu.mem_write(base, data)
    cpu.mem_map(STOP, 0x20000)
    cpu.reg_write(UC_ARM_REG_SP, STOP+0x1f000)
    cpu.reg_write(UC_ARM_REG_LR, STOP)
    return cpu


def modules(cpu, table):
    rows = []
    for index in range(32):
        address = word(cpu, table+index*4)
        if not address:
            return rows
        rows.append(dict(descriptor=hex(address), initializer=hex(word(cpu, address)),
                         resolver=hex(word(cpu, address+4)), name=string(cpu, word(cpu, address+8))))
    raise AssertionError('Unterminated module table')


def loader_sections(data, base):
    result = {}
    for name in ('.loadertext', '.download', '.mr_rwe__download', '.mr__core'):
        needle = name.encode()+b'\0'; start = 0; matches = []
        while (index := data.find(needle, start)) >= 0:
            start = index+len(needle)
            if index < 24:
                continue
            nxt, pointer, address, size, flags, reserved = struct.unpack_from('<6I', data, index-24)
            if pointer == base+index:
                matches.append(dict(record=hex(pointer-24), next=hex(nxt), start=hex(address), size=size, flags=hex(flags)))
        assert len(matches) == 1, (name, matches)
        result[name] = matches[0]
    return result


def supra_registration(data, segments):
    cpu = cpu_image(0x40800000, data)
    for base, raw, _ in segments:
        if 0x40800000 <= base < 0x40900000:
            cpu.mem_write(base, raw)
    rows = modules(cpu, 0x408e635c)
    assert len(rows) == 10 and not any(r['name'] == 'Dynamic Loader' for r in rows)
    gpu = next(r for r in rows if r['name'].startswith('GALcore'))
    assert gpu['initializer'] == '0x40839ee1'
    # Original initializer's task-entry construction, before native task creation.
    decoder = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for address, expected in ((0x4083a0e6, ('movw', 'r1, #0x9b63')),
                              (0x4083a0f2, ('movt', 'r1, #0x4083')),
                              (0x4083a106, ('bl', '#0x408b0330'))):
        instruction = next(decoder.disasm(bytes(cpu.mem_read(address, 4)), address))
        assert (instruction.mnemonic, instruction.op_str) == expected
    calls = []

    def hook(u, pc, size, unused):
        if 0x40839b62 <= pc <= 0x40839ba8 or pc == STOP:
            return
        a = [u.reg_read(r) for r in REGS]
        row = dict(boundary=hex(pc), args=[hex(x) for x in a])
        if pc == 0x408aaf80:
            put(u, a[0], 0x51000011); put(u, a[1], 0x51000012)
            row['model'] = 'Create opaque local connection pair; no real IPC'
        elif pc == 0x408af22a:
            assert string(u, a[0]) == 'GCSConnection'
            row.update(model='Namespace removal boundary only', name='GCSConnection')
        elif pc == 0x408b15b0:
            put(u, a[0], 0x51000013)
            row['model'] = 'Initialize opaque synchronization object'
        elif pc == 0x408b667a:
            assert a[0] == 0, row
            row['model'] = 'Success assertion checked, not bypassed'
        elif pc == 0x408af0dc:
            assert a[0] == 0x51000012 and a[2] == 0
            row.update(name=string(u, a[1]), model='Stop at original registration entry; no server substituted')
            assert row['name'] == 'GCSConnection'
            calls.append(row); u.emu_stop(); return
        else:
            raise AssertionError(('unexpected native boundary', row))
        calls.append(row)
        u.reg_write(UC_ARM_REG_R0, 0)
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(0x40839b63, STOP, count=10000)
    assert cpu.reg_read(UC_ARM_REG_PC) == 0x408af0dc
    return dict(modules=rows, task_entry='0x40839b63', registration=calls[-1], modeled_calls=calls)


def mid_initializer(data):
    # RAM-layout file begins at 40011000; keep the preceding unmapped-image
    # gap zero in the disclosed fixture rather than shift address identities.
    cpu = cpu_image(0x40000000, bytes(0x11000)+data)
    rows = modules(cpu, 0x400df37c)
    loader = next(r for r in rows if r['name'] == 'Dynamic Loader')
    assert loader['initializer'] == '0x4001aa48'
    calls = []; created = []

    def hook(u, pc, size, unused):
        if 0x4001aa48 <= pc <= 0x4001ab30 or pc == STOP:
            return
        a = [u.reg_read(r) for r in REGS]; row = dict(boundary=hex(pc), args=[hex(x) for x in a])
        result = 0
        if pc == 0x400a1ac8:
            put(u, a[1], 0x80); row['model'] = 'Configured scalar output'
        elif pc == 0x400ac1f8:
            result = 0x52000010; row['model'] = 'Current task handle'
        elif pc == 0x400a4538:
            put(u, a[1], 0x80); put(u, a[2], 0)
            row['model'] = 'Current task properties'
        elif pc == 0x400abfa4:
            target = word(u, u.reg_read(UC_ARM_REG_SP))
            assert a[1] == 0x4001fd00 and a[2] == 0x1000
            assert string(u, a[3]) == 'LoaderTask'
            put(u, target, 0x52000011)
            created.append(dict(entry=hex(a[1]), stack_size=a[2], name=string(u, a[3])))
            row['model'] = 'Record task construction; do not launch a real task'
        elif pc in (0x4009f050, 0x400a4398, 0x400a4698, 0x400a38a0):
            row['model'] = 'Task configuration/start boundary; inert'
        elif pc == 0x400b6e72:
            assert a[0] == 0, row; row['model'] = 'Success assertion checked'
        else:
            raise AssertionError(('unexpected native boundary', row))
        calls.append(row); u.reg_write(UC_ARM_REG_R0, result)
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(0x4001aa48, STOP, count=10000)
    assert cpu.reg_read(UC_ARM_REG_PC) == STOP and len(created) == 1
    begin, end = word(cpu, 0x4010c0e8), word(cpu, 0x4010c0ec)
    assert (begin, end) == (0x40da9500, 0x40f29500)
    return dict(modules=rows, constructed_tasks=created, configured_range=[hex(begin),hex(end)],
                configured_range_bytes=end-begin, modeled_calls=calls)


def mid_registration(data):
    cpu = cpu_image(0x40000000, bytes(0x11000)+data)
    calls = []; registrations = []; handle = 0x52000100

    def hook(u, pc, size, unused):
        nonlocal handle
        if 0x4001fd00 <= pc <= 0x4001fe40 or pc == STOP:
            return
        a = [u.reg_read(r) for r in REGS]; row = dict(boundary=hex(pc), args=[hex(x) for x in a]); result=0
        if pc == 0x400ac1f8:
            result=0x52000010; row['model']='Current task handle'
        elif pc == 0x4009a11c:
            row['model']='Task setup boundary'
        elif pc == 0x400a34d8:
            handle+=2;put(u,a[0],handle);put(u,a[1],handle+1)
            row['model']='Opaque local connection pair'
        elif pc == 0x400a9864:
            row.update(name=string(u,a[1]),model='Capture registration; first return modeled success')
            registrations.append(dict(name=row['name'], object=hex(a[0]), entry=hex(pc)))
            if len(registrations)==2:
                calls.append(row);u.emu_stop();return
        elif pc == 0x400a2f18:
            put(u,word(u,u.reg_read(UC_ARM_REG_SP)),0x52000200)
            row['model']='Opaque event descriptor'
        elif pc == 0x400d6948:
            row['model']='Event publication, not external input'
        elif pc == 0x400a6688:
            result=0x52000300;row['model']='Current resource context'
        elif pc == 0x400a67a8:
            result=0x52000301;row['model']='Local object descriptor'
        elif pc == 0x400a6270:
            put(u,a[2],0x52000302);row['model']='Object transfer into local context'
        else:
            raise AssertionError(('unexpected native boundary', row))
        calls.append(row);u.reg_write(UC_ARM_REG_R0,result)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE,hook)
    cpu.emu_start(0x4001fd00,STOP,count=10000)
    assert cpu.reg_read(UC_ARM_REG_PC)==0x400a9864
    assert [r['name'] for r in registrations]==['loader_pages','__LoaderConnection']
    return dict(task_entry='0x4001fd00',registrations=registrations,modeled_calls=calls,
                limit='Original task prefix, not a running loader service or program-admission test')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();root=a.workspace.resolve();a.output.mkdir(exist_ok=False)
    decoded=root/'outputs/hud-external-command-2026-11-30/decoded008'
    segments=[]
    for f in sorted(decoded.glob('5ffc-*.bin')):
        if 'flash' not in f.name:segments.append((int(f.stem.split('-')[1],16),f.read_bytes(),f.name))
    assert len(segments)==16
    supra=next(raw for base,raw,name in segments if name=='5ffc-40800000.bin')
    assert hashlib.sha256(supra).hexdigest()==OS_SHA
    mid=root/'outputs/v3-bmw-mid-paired-2026-12-03/work/g30-mid/3318_full.bin'
    with mid.open('rb') as f:
        image=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        assert hashlib.sha256(image).hexdigest()==MID_SHA
        data=image[:0x3ef000]
    results={}
    try:
        results['supra_gcs_registration']=supra_registration(supra,segments)
        results['mid_loader_initializer']=mid_initializer(data)
        results['mid_loader_registration']=mid_registration(data)
        results['mid_sections']=loader_sections(data,0x40011000)
        metadata=next(raw for base,raw,name in segments if name=='5ffc-408da720.bin')
        results['supra_sections']=loader_sections(metadata,0x408da720)
        assert results['mid_sections']['.download']['size']==0x180000
        assert results['supra_sections']['.download']['size']==0
        # Mid actually includes a loader despite these two zero extents.
        assert all(results[k][n]['size']==0 for k in ('mid_sections','supra_sections') for n in ('.loadertext','.mr_rwe__download'))
        results['supra_exact_server_name_occurrences']=[dict(file=name,address=hex(base+raw.index(b'__LoaderConnection\0'))) for base,raw,name in segments if b'__LoaderConnection\0' in raw]
        results.update(passed=True,scope=__doc__,supra_os_sha256=OS_SHA,mid_ram_image_sha256=MID_SHA,
                       source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       limitations=['Native register-entry reachability with disclosed OS models; not external permission or server execution.',
                                    'Mid loader is comparison evidence, not a component installed or activated in Supra.',
                                    'No exact-name occurrences is supporting evidence only, not a universal service-absence proof.'])
        (a.output/'report.json').write_text(json.dumps(results,indent=2)+'\n')
        print(json.dumps({k:results[k] for k in ('passed','supra_exact_server_name_occurrences')},indent=2))
    except BaseException as error:
        (a.output/'failure.json').write_text(json.dumps(dict(error=repr(error),completed=results),indent=2)+'\n')
        raise


if __name__=='__main__':main()
