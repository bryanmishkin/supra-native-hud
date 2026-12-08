#!/usr/bin/env python3
"""Offline RPM age evidence: pinned native consumer, original receipt log.

Executes the captured HMI scalar decoder, not an ECU/source emulator. Modeled
boundaries are an in-memory stream, validity/notification sinks and return.
No vehicle/network operations or writes to retained inputs.
"""
import argparse, hashlib, json, math, re, statistics, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC
from v3_most_20261203.elf_audit import View

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def stats(values):
    v=sorted(values)
    return dict(n=len(v),minimum=v[0],median=statistics.median(v),p95=v[math.ceil(.95*len(v))-1],maximum=v[-1]) if v else None

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);root=a.workspace.resolve()
    hmi=root/'outputs/continuous-live-2026-11-16/HmiMain3D'
    lib=root/'outputs/car-session-return/runtime/libhmibase.so'
    jac=root/'outputs/v3-most-backend-2026-12-03/supra-jacinto-boot-files/supra-JacintoBoot-0-expanded/bin/HUJacintoStage1'
    expected=['fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935',
              '14d7681c9aa012d91c6ae5192c1dbbdb0b2c1f293f38382383d9ebe485503bfa',
              '7771e818482a39b3a3207b99230af8fbdcf3d0cb972ea6dbcb1fc3e827f94d4e']
    assert [sha(x) for x in (hmi,lib,jac)]==expected,'Unexpected retained input'
    v=View(hmi);j=View(jac)
    # Constructor's relocated EngineSpeed2 vtable and function registration
    # refer to the same concrete parent subobject, +0x4584.
    with hmi.open('rb') as f:
        e=ELFFile(f);symbols=e.get_section_by_name('.dynsym')
        vt=next(s for s in symbols.iter_symbols() if s.name=='_ZTVN11CPxyVehicle13CEngineSpeed2E')
        assert vt['st_value']==0x39d9f28
        table=struct.unpack('<17I',v.read(vt['st_value'],68));assert table[8]==0x24625d4
        got=0x2490e94+8+struct.unpack('<I',v.read(0x2490ed8,4))[0]
        key=struct.unpack('<I',v.read(0x247bee8,4))[0]
        rel=e.get_section_by_name('.rel.dyn');rs=e.get_section(rel['sh_link'])
        matches=[rs.get_symbol(r['r_info_sym']).name for r in rel.iter_relocations() if r['r_offset']==got+key]
        assert matches==['_ZTVN11CPxyVehicle13CEngineSpeed2E'],matches
    binding=v.dump(0x2478870,20);assert binding[-2].endswith('mov r2, #0xcd0')
    trace=dict(hmi_binding=binding,hmi_constructor=v.dump(0x247b5cc,48),hmi_decoder=v.dump(0x24625d4,144),
               jacinto_property_constructor=j.dump(0x2f41e8,116),
               jacinto_log_only_callback=j.dump(0x1c01a4,52),
               jacinto_property_vtable=[hex(x) for x in struct.unpack('<20I',j.read(0x567650,80))])
    (a.out/'native-trace.json').write_text(json.dumps(trace,indent=2)+'\n')
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
    def load(path,ranges,base=0):
        with path.open('rb') as f:
            e=ELFFile(f)
            for address,size in ranges:
                for seg in e.iter_segments():
                    if seg['p_type']=='PT_LOAD' and seg['p_vaddr']<=address and address+size<=seg['p_vaddr']+seg['p_filesz']:
                        f.seek(seg['p_offset']+address-seg['p_vaddr']);u.mem_map(base+address,size);u.mem_write(base+address,f.read(size));break
                else:raise ValueError(hex(address))
    load(hmi,[(0x2462000,0x1000),(0x2191000,0x2000),(0x2195000,0x2000),(0x2182000,0x1000),(0x210000,0x1000)])
    load(lib,[(0x3a000,0x1000)],0x50000000)
    OBJ,MSG,VT,READ,END,STACK=0x10000000,0x10001000,0x10002000,0x10003000,0x10004000,0x10010000
    u.mem_map(OBJ,0x5000);u.mem_map(STACK,0x10000)
    u.mem_write(MSG+12,struct.pack('<I',VT));u.mem_write(VT+8,struct.pack('<I',READ));state={}
    def ret(value=None):
        if value is not None:u.reg_write(UC_ARM_REG_R0,value)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    def hook(uc,addr,size,unused):
        if addr==END:uc.emu_stop()
        elif addr==READ:
            n=uc.reg_read(UC_ARM_REG_R2);pos=state['position'];data=state['payload']
            if pos+n>len(data):ret(0)
            else:uc.mem_write(uc.reg_read(UC_ARM_REG_R1),data[pos:pos+n]);state['position']+=n;ret(1)
        elif addr==0x210574:uc.reg_write(UC_ARM_REG_PC,0x5003a77c)
        elif addr==0x21929c8:state['valid']=bool(uc.reg_read(UC_ARM_REG_R1));ret()
        elif addr==0x21824ac:state['notifications']+=1;ret()
        elif addr==0x21954d0:state['error']=uc.reg_read(UC_ARM_REG_R1);ret(0)
    u.hook_add(UC_HOOK_CODE,hook)
    def run(payload):
        state.clear();state.update(payload=payload,position=0,valid=True,notifications=0,error=None)
        u.mem_write(OBJ,b'\0'*256);u.mem_write(MSG+8,b'\x0c')
        for reg,value in [(UC_ARM_REG_R0,OBJ),(UC_ARM_REG_R1,MSG),(UC_ARM_REG_SP,STACK+0xf000),(UC_ARM_REG_LR,END)]:u.reg_write(reg,value)
        u.emu_start(0x24625d4,END,count=2000);assert u.reg_read(UC_ARM_REG_PC)==END
        return u.reg_read(UC_ARM_REG_R0),struct.unpack('<H',u.mem_read(OBJ+0x78,2))[0]
    cases=0
    for value in list(range(0,65536,257))+[0,1,24680,26000,30800,65535]:
        payload=struct.pack('>H',value)
        for _ in range(2):
            result,actual=run(payload)
            assert result==1 and actual==value and state['position']==2 and state['valid'] and state['notifications']==2
            cases+=1
    for n in (0,1):
        result,_=run(b'\x65\x90'[:n]);assert result==0 and not state['valid'] and state['notifications']==0;cases+=1
    result,actual=run(b'\x65\x90\x12\x34')
    assert result==1 and actual==26000 and state['position']==2;cases+=1
    # This consumer does not itself require end-of-payload. Production DSI
    # feed's exact-two-byte validation remains a separate, stricter boundary.
    log=root/'outputs/v1-repeat-cold-failure-2026-11-17/ten-minute-boot/engine-speed-unplugged.log'
    lines=log.read_text().splitlines();gets=[];samples=[]
    for number,line in enumerate(lines,1):
        m=re.fullmatch(r'GET (\d+) sent=(\d+) success=1',line)
        if m:gets.append(dict(line=number,at_ms=int(m[1])))
        m=re.fullmatch(r'ENGINE (\d+) op=12 data=([0-9a-f]{4})',line)
        if m:samples.append(dict(line=number,at_ms=int(m[1]),raw=int(m[2],16)))
    assert len(gets)==12 and samples and all(b['at_ms']>=a['at_ms'] for a,b in zip(samples,samples[1:]))
    after=[s for s in samples if s['at_ms']>gets[-1]['at_ms']+1000]
    gap=lambda s:stats([b['at_ms']-a['at_ms'] for a,b in zip(s,s[1:])])
    original=dict(sha256=sha(log),samples=len(samples),own_gets=len(gets),window_ms=[samples[0]['at_ms'],samples[-1]['at_ms']],
                  receipt_gaps_ms=gap(samples),after_last_own_get_plus_1s=dict(samples=len(after),receipt_gaps_ms=gap(after)),
                  equal_adjacent_values=sum(a['raw']==b['raw'] for a,b in zip(samples,samples[1:])),
                  scope='Original local receipt timestamps; no ECU clock, acquisition timestamp, other-client requests or physical display clock')
    (a.out/'original-receipts.json').write_text(json.dumps(dict(gets=gets,samples=samples),indent=2)+'\n')
    report=dict(input_sha256=dict(zip(('captured_hmi','captured_hmibase','version_matched_jacinto_not_live_hash_match'),expected)),
                native_decoder_cases=cases,raw_kind='u16 big-endian; payload consumes two bytes; no acquisition timestamp',
                repeated_value='Repeated native decoder calls notify; identical numeric values do not establish unchanged source age',
                native_boundaries=['in-memory IHmiStream','validity/notification/error sinks','native UInt16 reader'],
                original_log=original,producer_age_established=False,
                unresolved='Actual upstream Vehicle.EngineSpeed2 measurement/filter/cache clock and GET refresh semantics; Jacinto log callback is not a producer',
                physical_25ms_50ms_qualified=False)
    (a.out/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':main()
