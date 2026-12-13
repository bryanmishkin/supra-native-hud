#!/usr/bin/env python3
"""Execute native FP enable/query/disable against extracted emulator MMIO code.

Exact retained Thumb driver code runs in Unicorn. Its interrupt-lock/unlock
boundaries are inert fixtures. The C register block and ready assertion are
extracted from each real model source. No vehicle I/O or firmware mutation.
"""
import argparse, ctypes, hashlib, json, subprocess
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_READ
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC
from fp_external_irq import transform

p=argparse.ArgumentParser(description=__doc__)
for n in ('source','firmware','output'): p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False)
firmware=a.firmware.read_bytes()
assert hashlib.sha256(firmware).hexdigest()=='e319c4f78caed328d040f6ea47ed4b9294f8a8be9d31b938954aa80bffb66ce5'
original=a.source.read_text()
prefix=r'''
#include <stdint.h>
#include <string.h>
typedef struct {unsigned char reg[0x1000000];} MiniKss;
static MiniKss state;static int levels[256];
static uint32_t reg32(MiniKss*s,uint32_t a){uint32_t v;memcpy(&v,s->reg+a-0xb0000000u,4);return v;}
static void stl_le_p(void*p,uint32_t v){memcpy(p,&v,4);}
static void irc_set(MiniKss*s,int n,int v){(void)s;levels[n]=!!v;}
void reset(void){memset(&state,0,sizeof state);memset(levels,0,sizeof levels);}
uint32_t read_reg(uint32_t a){return reg32(&state,a);}
int irq(unsigned b){return levels[69+b];}
void write_reg(uint32_t a,uint64_t v,unsigned z){MiniKss*s=&state;for(unsigned k=0;k<z;k++)s->reg[a-0xb0000000u+k]=v>>(8*k);
'''
results={}
for label,text in [('control',original),('candidate',transform(original))]:
    start=text.index('    /* External IRQ aliases:') if label=='candidate' else text.index('    if ((a & ~3u) == 0xB0620010u ||')
    end=text.index('    if ((a & ~3u) == 0xB0A12408u',start)
    edge=next(line.split('s->link.rdylv = lv; ',1)[1] for line in text.splitlines() if 's->link.rdylv = lv; stl_le_p' in line)
    c=a.output/(label+'.c');c.write_text(prefix+text[start:end]+'}\nvoid edge(unsigned rb){MiniKss*s=&state;'+edge+'}\n')
    libpath=a.output/(label+'.dylib');cmd=['clang','-O2','-shared','-fPIC',str(c),'-o',str(libpath)]
    (a.output/(label+'-command.json')).write_text(json.dumps(cmd,indent=2)+'\n')
    run=subprocess.run(cmd,text=True,capture_output=True);(a.output/(label+'-build.stderr')).write_text(run.stderr);run.check_returncode()
    lib=ctypes.CDLL(str(libpath.resolve()));lib.write_reg.argtypes=[ctypes.c_uint32,ctypes.c_uint64,ctypes.c_uint];lib.read_reg.argtypes=[ctypes.c_uint32];lib.read_reg.restype=ctypes.c_uint32
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x01000000,(len(firmware)+4095)&~4095);u.mem_write(0x01000000,firmware)
    u.mem_map(0x20000000,0x40000);u.mem_map(0xb0620000,0x1000);u.mem_write(0x20000001,b'\x1c')
    stop=0x2003f000;locks=[];writes=[]
    def code(uc,address,size,data):
        if address==stop:uc.emu_stop()
        elif address in (0x1033974,0x1033978):
            locks.append(hex(address));uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
    def memory(uc,access,address,size,value,data):
        if access==UC_MEM_READ: # Refill only the exact modeled register.
            uc.mem_write(address,int(lib.read_reg(address&~3)).to_bytes(4,'little')[(address&3):(address&3)+size])
        else:
            writes.append(dict(address=hex(address),value=value,size=size));lib.write_reg(address,value,size)
    u.hook_add(UC_HOOK_CODE,code);u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,memory,begin=0xb0620000,end=0xb0620fff)
    def invoke(address):
        u.reg_write(UC_ARM_REG_R0,0x20000000);u.reg_write(UC_ARM_REG_SP,0x20030000);u.reg_write(UC_ARM_REG_LR,stop|1)
        u.emu_start(address|1,stop+2,count=1000)
        assert u.reg_read(UC_ARM_REG_PC)==stop,'Native helper did not return'
        return u.reg_read(UC_ARM_REG_R0)
    lib.reset();lib.edge(28);masked_initial=not lib.irq(28)
    invoke(0x1058d68);enabled=invoke(0x1058d8e)
    assert not lib.read_reg(0xb062000c)&(1<<28), 'Native activation must clear old pending'
    lib.edge(28);edge_enabled=bool(lib.irq(28))
    invoke(0x1058d54);disabled=invoke(0x1058d8e);masked_pending=not lib.irq(28)
    pending_preserved=bool(lib.read_reg(0xb062000c)&(1<<28))
    lib.write_reg(0xb0620004,1<<28,4);pending_reasserts=bool(lib.irq(28))
    lib.write_reg(0xb0620010,1<<28,4);clear_drops=not lib.irq(28)
    r=dict(native_enabled_query=enabled,native_disabled_query=disabled,masked_initial=masked_initial,edge_enabled=edge_enabled,masked_pending=masked_pending,pending_preserved=pending_preserved,pending_reasserts=pending_reasserts,clear_drops=clear_drops,lock_boundaries=locks,native_writes=writes)
    if label=='candidate':
        assert enabled==1 and disabled==0 and all(r[k]for k in ('masked_initial','edge_enabled','masked_pending','pending_preserved','pending_reasserts','clear_drops'))
        lib.write_reg(0xb0620004,1<<9,4);lib.write_reg(0xb062000b,0x10,1)
        assert lib.read_reg(0xb0620000)==1<<9
        lib.edge(28);assert not lib.irq(28)
        lib.write_reg(0xb0620007,0x10,1);assert lib.irq(28) and lib.read_reg(0xb0620000)==((1<<9)|(1<<28))
        lib.write_reg(0xb0620013,0x10,1);assert not lib.irq(28) and not(lib.read_reg(0xb062000c)&(1<<28))
        r['subword_aliases_and_unrelated_enable_preserved']=True
    else:assert enabled==0 and not masked_initial and not masked_pending
    results[label]=r
results.update(passed=True,scope=__doc__,source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),firmware_sha256=hashlib.sha256(firmware).hexdigest(),native_boundaries_modeled=['Interrupt lock/unlock only'],physical_timing_verified=False)
results['compiler']=subprocess.check_output(['clang','--version'],text=True).splitlines()[0]
results['artifacts']={f.name:hashlib.sha256(f.read_bytes()).hexdigest()for f in a.output.iterdir()if f.is_file()}
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
