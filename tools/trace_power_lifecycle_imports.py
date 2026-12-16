#!/usr/bin/env python3
"""Execute retained OnOff main's registration construction, without OS or IPC.

Only native main/entry constructors execute. String storage, component-address
construction and application-manager initialization are inert disclosed fixtures.
Stop before application startup. This cannot establish live service availability,
power-state meanings, or a safe shutdown subscription for the HUD.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

PIN = '8761d0e00068a55121ece9c872e02ffb84fe98099b3fd7941342ff788a645f7a'

def run(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PIN, 'unexpected input'
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    with path.open('rb') as f:
        elf = ELFFile(f)
        segments = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
        lo = min(s['p_vaddr'] for s in segments) & ~4095
        hi = (max(s['p_vaddr'] + s['p_memsz'] for s in segments) + 4095) & ~4095
        u.mem_map(lo, hi-lo)
        for s in segments:
            u.mem_write(s['p_vaddr'], s.data())
        plt = elf.get_section_by_name('.plt')
        plt_lo, plt_hi = plt['sh_addr'], plt['sh_addr'] + plt['sh_size']
    u.mem_map(0x70000000, 0x20000)
    u.reg_write(UC_ARM_REG_SP, 0x7001f000)
    u.reg_write(UC_ARM_REG_R0, 1)
    u.reg_write(UC_ARM_REG_R1, 0x70000000)
    strings, imports, exports, fixtures = {}, [], [], []
    def reg(r): return u.reg_read(r)
    def word(p): return struct.unpack('<I', u.mem_read(p, 4))[0]
    def cstring(p):
        b = bytearray()
        for i in range(256):
            ch = u.mem_read(p+i, 1)
            if ch == b'\0': return b.decode('ascii')
            b.extend(ch)
        raise ValueError('unbounded string')
    def ret(): u.reg_write(UC_ARM_REG_PC, reg(UC_ARM_REG_LR))
    def hook(uc, pc, size, data):
        r0, r1, r2, r3, sp = [reg(r) for r in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP)]
        if pc == 0x1dd178:
            uc.emu_stop()
        elif pc == 0x11fc24:
            fixtures.append('application-manager initialization modeled, no service launch')
            uc.reg_write(UC_ARM_REG_R0, 0)
            ret()
        elif pc == 0x11c200:
            strings[r0] = cstring(r1)
            ret()
        elif pc == 0x11c428:
            strings[r0] = strings[r1]
            ret()
        elif pc == 0x11be28:
            ret()
        elif pc == 0x11bc60:
            assert r2 <= 4096
            uc.mem_write(r0, bytes(uc.mem_read(r1, r2)))
            ret()
        elif pc == 0x11c044:
            # Constructor boundary; native caller supplies the two integers.
            uc.mem_write(r0, struct.pack('<II', r1, r2))
            ret()
        elif pc == 0x11cd98:
            imports.append(dict(name=strings[r1], index=r2, arg3=r3,
                                arg4=word(sp)&65535, response_deserializer=hex(word(sp+4)),
                                event_serializer=hex(word(sp+8)), constructor=hex(pc)))
            # Execute original constructor; only CHBString copies are modeled.
        elif pc == 0x11db08:
            exports.append(dict(name=cstring(r1), address_args=[r2,r3],
                                arg4=word(sp)&65535,arg5=word(sp+4)&65535,
                                callbacks=[hex(word(sp+8)),hex(word(sp+12))],constructor=hex(pc)))
        elif plt_lo <= pc < plt_hi:
            raise RuntimeError('unmodeled external boundary '+hex(pc))
    u.hook_add(UC_HOOK_CODE, hook)
    u.emu_start(0x121f08, 0x1dd178, count=20000)
    assert reg(UC_ARM_REG_PC) == 0x1dd178, 'did not reach pre-startup boundary'
    assert len(imports) == 25
    info = [r for r in imports if 'DSYSNBTLifecycleInfo' in r['name']]
    return dict(input_sha256=PIN, native_entry='0x121f08', stopped_before='0x1dd178',
                imports=imports, exports=exports, lifecycle_info_imports=info,
                fixtures=fixtures+['CHBString construct/copy/destruct', 'component-address storage', 'bounded memcpy'],
                live_service_or_subscription_executed=False,
                limits='Registration construction only; no state enum, delivery, sleep transition or HUD compatibility proved.')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    with a.output.open('x') as f:
        result=run(a.input)
        json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps({k:result[k] for k in ('lifecycle_info_imports','live_service_or_subscription_executed','limits')},indent=2))
