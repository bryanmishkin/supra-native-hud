#!/usr/bin/env python3
"""Execute pinned HMI sport getters/scale conversion with explicit input fixtures.
Does not emulate transport, receiver rendering, or live vehicle availability.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

p = argparse.ArgumentParser()
p.add_argument('hmi', type=Path)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
sha = hashlib.sha256(a.hmi.read_bytes()).hexdigest()
assert sha == 'fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'
u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
with a.hmi.open('rb') as f:
    elf = ELFFile(f)
    for address, size in [(0xf50000,0x2000),(0x2472000,0x1000),(0x2191000,0x1000),(0xd8a000,0x1000)]:
        for seg in elf.iter_segments():
            if seg['p_vaddr'] <= address and address+size <= seg['p_vaddr']+seg['p_filesz']:
                f.seek(seg['p_offset']+address-seg['p_vaddr'])
                u.mem_map(address,size); u.mem_write(address,f.read(size)); break
        else: raise ValueError(hex(address))
OBJ, VEH, STACK, END = 0x10000000,0x10010000,0x10030000,0x10040000
u.mem_map(OBJ,0x1000); u.mem_map(VEH,0x10000); u.mem_map(STACK,0x10000);u.mem_map(END,0x1000)
state = {}
def write32(at, value): u.mem_write(at,struct.pack('<I',value))
def hook(uc, address, size, unused):
    if address in (END,0xf509b0): uc.emu_stop(); return
    if address == 0x2191910: # Native property-validity result is an explicit fixture.
        uc.reg_write(UC_ARM_REG_R0,int(state['valid']))
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
    elif address == 0x21915c4: # Property error-report helper; not an established GET.
        uc.reg_write(UC_ARM_REG_R0,0)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
    elif address in (0x2472d5c,0x2472d98):
        write32(uc.reg_read(UC_ARM_REG_R1),state['power_scale' if address==0x2472d5c else 'torque_scale'])
        uc.reg_write(UC_ARM_REG_R0,int(state['valid']))
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_CODE,hook)
def run(entry, argument=0):
    u.reg_write(UC_ARM_REG_R1,argument)
    u.reg_write(UC_ARM_REG_R0,OBJ);u.reg_write(UC_ARM_REG_SP,STACK+0xf000)
    u.reg_write(UC_ARM_REG_LR,END);u.emu_start(entry,END,count=1000)
    assert u.reg_read(UC_ARM_REG_PC) in (END,0xf509b0),'Instruction limit or unexpected exit'
    return u.reg_read(UC_ARM_REG_R0)
write32(OBJ+0x40,VEH)
checks=0
for field,entry in [(0x78,0xf51128),(0x79,0xf51184)]:
    for valid in (True,False):
        state['valid']=valid
        for raw in range(256):
            u.mem_write(VEH+0x37a4+field,bytes([raw]))
            result=run(entry)
            assert result == (raw if valid and raw<=100 else 255),(entry,valid,raw,result)
            checks+=1
scales=[]
state['valid']=True
for code in range(16):
    state.update(power_scale=code,torque_scale=code)
    write32(OBJ+0x78,0xdead);write32(OBJ+0x7c,0xdead)
    run(0xf508a0)
    power,torque=struct.unpack('<II',u.mem_read(OBJ+0x78,8))
    ep=(code+1)*80 if code<12 else {12:120,13:200}.get(code,0xdead)
    et=(code+1)*80 if code<12 else {12:120,13:200,14:40}.get(code,0xdead)
    assert (power,torque)==(ep,et),(code,power,torque)
    scales.append(dict(code=code,power_scale=power,torque_scale=torque,unchanged_sentinel=0xdead))
unit_labels={}
for kind,entry,known in [('power',0xd8a424,{0:0x20002e18,1:0x20002e10}),('torque',0xd8a464,{0:0x200060c0,1:0x200060b0,2:0x200060b8})]:
    observed={}
    for code in range(256):
        run(entry,code)
        label=struct.unpack('<I',u.mem_read(OBJ,4))[0]
        assert label==known.get(code,0x200012d0),(kind,code,label)
        if code in known: observed[str(code)]=hex(label)
    unit_labels[kind]=observed
report=dict(reference_sha256=sha,native_percentage_cases_passed=checks,native_unit_label_cases_passed=512,unit_label_resource_ids=unit_labels,percentage_valid_range=[0,100],unavailable=255,native_scale_cases=scales,property_bindings={'0xc7a':'scale metadata at Vehicle+0x3718','0xc7b':'percentage pair at Vehicle+0x37a4'},fixtures=['Vehicle object storage','property-validity result','scale getter results','unavailable-property helper returns without I/O'],limits='Isolated native HMI code execution. Physical units, wire payload decoding, live availability and relation to ActualValueTorque2 remain unverified.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'percentage_cases_passed':checks,'scale_cases_passed':len(scales),'unit_label_cases_passed':512,'output':str(a.output)}))
