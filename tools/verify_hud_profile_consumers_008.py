#!/usr/bin/env python3
"""Execute six exact008 signal4 callbacks with bounded synthetic signal states."""
import argparse, hashlib, json, struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_SP
SHA = "4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e"
ENTRIES = (0x2c913e, 0x2ca262, 0x2ca3ec, 0x2ca502, 0x2cca22, 0x2ce0f8)
def verify(path):
    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != SHA:
        raise ValueError("Requires original008 graphics image")
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(0x10000, 0x3000000)
    cpu.mem_write(0x10000, image)
    table, s1, s4, s5 = 0x51c05c, 0x2800000, 0x2801000, 0x2802000
    for offset, address in ((4,s1),(16,s4),(20,s5)):
        cpu.mem_write(table+offset, struct.pack("<I",address))
    publications, getters = [], {}
    def hook(uc, address, size, data):
        if address == 0x191178:
            publications.append([hex(uc.reg_read(UC_ARM_REG_R1)), uc.mem_read(uc.reg_read(UC_ARM_REG_R0),1)[0]])
        elif address == 0x191184:
            signal = uc.reg_read(UC_ARM_REG_R1)
            if signal not in getters:
                raise RuntimeError(f"Unmodeled getter {signal:#x}")
            uc.mem_write(uc.reg_read(UC_ARM_REG_R0), bytes([getters[signal]]))
        else:
            return
        uc.reg_write(UC_ARM_REG_R0,0)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
    cpu.hook_add(UC_HOOK_CODE,hook,begin=0x191178,end=0x191184)
    cases=[]
    # Sparse and permissive unrelated-signal states expose both sides of gates.
    for gate in (0,1):
        for entry in ENTRIES:
            for profile in [0]+[1<<bit for bit in range(32)]:
                cpu.mem_write(s1,bytes([255 if gate else 0])*128)
                cpu.mem_write(s4,struct.pack("<I",profile))
                cpu.mem_write(s5,struct.pack("<I",0))
                cpu.mem_write(0x25bce6c,bytes(128))
                cpu.mem_write(0x2900000,bytes(4096))
                getters.clear();getters.update({0x153:2 if gate else 0,0x68:0,0x209:0})
                publications.clear()
                cpu.reg_write(UC_ARM_REG_SP,0x2900800)
                cpu.reg_write(UC_ARM_REG_R0,4);cpu.reg_write(UC_ARM_REG_R1,s4)
                cpu.reg_write(UC_ARM_REG_LR,0x2a00001)
                cpu.emu_start(entry|1,0x2a00000,count=10000)
                if cpu.reg_read(UC_ARM_REG_PC)!=0x2a00000:
                    raise RuntimeError("Callback did not return")
                cases.append(dict(entry=hex(entry),gate=gate,profile=hex(profile),publications=list(publications)))
    return dict(binary_sha256=SHA,cases=cases,count=len(cases),
                boundaries={"0x191178":"observe one-byte publications; no subscriber dispatch", "0x191184":"supply documented synthetic scalar getter values"},
                scope="Original callback instructions and native 0x2ce648 execute; synthetic signal buffers. No downstream subscriber execution, vehicle contact or firmware edits. Bounded isolated-bit cases, not full policy/whole-program proof.")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--image",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    r=verify(a.image);a.output.write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps({"cases":r["count"],"published_signals":sorted({x[0] for c in r["cases"] for x in c["publications"]})}))
