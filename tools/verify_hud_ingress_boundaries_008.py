#!/usr/bin/env python3
"""Execute exact-008 image lookup, debug parser and auxiliary mode builder offline.

No networking, instruction patches, vehicle commands or firmware redistribution.
This is a boundary verifier, not an external upload sender.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

HASHES = {
    'image': '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e',
    'data': 'bb8aa02a0523f1e1e68c0dbba9ce8e2e4ec9d73903e38c8d9ce27027088da996',
    'aux': '1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8',
}
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)
STOP = 0x30ff000

class Native:
    def __init__(self):
        self.u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        self.u.mem_map(0x3000000, 0x100000)
        self.events = []
        self.hooks = {}
        self.u.hook_add(UC_HOOK_CODE, self.intercept)

    def intercept(self, uc, pc, size, unused):
        if pc in self.hooks:
            self.hooks[pc]()
            uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def load(self, address, blob, size=None):
        self.u.mem_map(address, size or ((len(blob)+4095)&~4095))
        self.u.mem_write(address, blob)

    def word(self, address):
        return struct.unpack('<I', self.u.mem_read(address, 4))[0]

    def string(self, address):
        result = bytearray()
        for i in range(512):
            value = self.u.mem_read(address+i, 1)[0]
            if not value:
                return bytes(result)
            result.append(value)
        raise ValueError('unterminated fixture string')

    def call(self, address, *args):
        self.events.clear()
        for reg, value in zip(REGS, args):
            self.u.reg_write(reg, value)
        self.u.reg_write(UC_ARM_REG_SP, 0x30fe000)
        self.u.reg_write(UC_ARM_REG_LR, STOP|1)
        self.u.emu_start(address|1, STOP, count=200000)
        assert self.u.reg_read(UC_ARM_REG_PC) == STOP, 'instruction budget exhausted'
        return self.u.reg_read(UC_ARM_REG_R0)


def verify(blobs):
    n = Native()
    n.load(0x10000, blobs['image'])
    n.load(0xc60000, blobs['data'], 0x300000)
    # Native resolver and strcmp, no I/O hooks. All built-in names plus paths.
    count = n.u.mem_read(0x494670, 1)[0]
    assert count == 45
    images = []
    for i in range(count):
        name = n.string(n.word(0xc7fbac+4*i))
        expected = n.word(0xc7fc60+4*i)
        for prefix in (b'', b'/tmp/uploaded/', b'C:\\uploaded\\'):
            n.u.mem_write(0x3001000, prefix+name+b'\0')
            assert n.call(0x156378, 0x3001000) == expected
        images.append({'name':name.decode(), 'descriptor':hex(expected)})
    for name in (b'our_uploaded_408x132.bmp', b'/tmp/our_uploaded_408x132.bmp', b''):
        n.u.mem_write(0x3001000, name+b'\0')
        assert n.call(0x156378, 0x3001000) == 0
    assert n.call(0x156378, 0) == 0
    # Execute the entire parser and real memcpy; intercept only response effects
    # and the downstream command consumer. This does not prove outer admission.
    def acknowledge():
        n.events.append({'ack':n.string(0x3001000)[:4].hex()})
    def reject():
        n.events.append({'nrc':n.u.reg_read(UC_ARM_REG_R0)})
    def consume():
        size = n.u.reg_read(UC_ARM_REG_R0)
        pointer = n.u.reg_read(UC_ARM_REG_R1)
        n.events.append({'command_bytes':bytes(n.u.mem_read(pointer,size)).hex()})
        n.u.reg_write(UC_ARM_REG_R0,0)
    n.hooks = {0x153fa4:acknowledge, 0x154022:reject, 0x13d39c:consume}
    session = 0xd5cef4
    rows = []
    for enabled in (0,1):
        for raw in (bytes.fromhex('3101fe60'), bytes.fromhex('3102fe60'),
                    bytes.fromhex('3101fe61')+b'imgviewHUD probe\0',
                    bytes.fromhex('3101fe80'), bytes.fromhex('3101fe81'),
                    bytes.fromhex('3101fe6000'), bytes.fromhex('3102fe6000')):
            n.u.mem_write(session,bytes([enabled]))
            n.u.mem_write(0x3001000,raw+b'\0')
            result=n.call(0x153ecc,len(raw),0x3001000)
            after=n.u.mem_read(session,1)[0]
            if raw==bytes.fromhex('3101fe60'):
                assert after==1 and n.events==([{'nrc':0x22}] if enabled else [{'ack':raw.hex()}])
            elif raw==bytes.fromhex('3102fe60'):
                assert after==0 and n.events==([{'ack':raw.hex()}] if enabled else [{'nrc':0x22}])
            elif raw[1:4]==bytes.fromhex('01fe61'):
                assert after==enabled
                assert n.events==([{'command_bytes':raw[4:].hex()}] if enabled else [])
                assert result==(0 if enabled else 0xffffffff)
            elif len(raw)>4:
                assert after==enabled and n.events==[{'nrc':0x13}]
            else:
                assert after==enabled and not n.events and result==0xffffffff
            rows.append({'request':raw.hex(),'before':enabled,'after':after,'return':hex(result),'effects':list(n.events)})
    # Actual auxiliary payload builder, including real memset/memcpy. Stop the
    # transport at its entry: these bytes belong to IPC, not Ethernet or UDS.
    a=Native();a.load(0x1000000,blobs['aux'])
    def transport():
        args=[a.u.reg_read(r) for r in REGS]
        pointer=a.word(a.u.reg_read(UC_ARM_REG_SP))
        a.events.append({'arguments':args,'payload':bytes(a.u.mem_read(pointer,args[3])).hex()})
        a.u.reg_write(UC_ARM_REG_R0,0)
    a.hooks={0x105fb66:transport}
    mode_rows=[]
    for mode,sub,size,present in ((1,2,0,False),(2,0,0,False),(2,0,1,True),(2,0,32,True),(2,0,33,True),(2,0,32,False)):
        payload=bytes(range(1,34));a.u.mem_write(0x3001000,payload)
        assert a.call(0x10f23e8,mode,sub,0x3001000 if present else 0,size)==0
        expected=bytes([mode,sub])+((payload[:size]+bytes(32-size)) if present and 0<size<=32 else bytes(32))
        assert a.events==[{'arguments':[1,3,1,34],'payload':expected.hex()}]
        mode_rows.append({'mode':mode,'submode':sub,'input_length':size,'input_present':present,'transport':a.events[0]})
    # Recover the auxiliary initialized tables by executing its own startup copy.
    # The run ends before hardware initialization. All subsequent writes are emulated.
    a.u.mem_map(0,0x40000);a.u.mem_map(0x1a00000,0x100000)
    a.u.mem_map(0xb0600000,0x100000)
    a.u.reg_write(UC_ARM_REG_R0,0x1000184)
    a.u.reg_write(UC_ARM_REG_SP,0x30fe000)
    a.u.emu_start(0x100045d,0x1000942,count=10000000)
    assert a.u.reg_read(UC_ARM_REG_PC)==0x1000942
    assert bytes(a.u.mem_read(0x1dcb4,8))==bytes.fromhex('220023fe03000000')
    status=[0]
    def storage_status():
        assert a.u.reg_read(UC_ARM_REG_R0)==0x1b
        a.u.mem_write(a.u.reg_read(UC_ARM_REG_R1),bytes(status))
        a.u.reg_write(UC_ARM_REG_R0,0)
    a.hooks={0x103f684:storage_status}
    storage_writes=[]
    a.u.hook_add(UC_HOOK_MEM_WRITE,lambda uc,access,address,size,value,user: storage_writes.append(hex(address)),begin=0xb0600000,end=0xb06fffff)
    config_address=0xb063a7a6
    read_cases=[]
    for value in range(256):
        a.u.mem_write(config_address,bytes([value]))
        context=bytearray(32)
        struct.pack_into('<I',context,8,1)
        struct.pack_into('<H',context,0x10,0xfe23)
        struct.pack_into('<I',context,0x14,0x3003000)
        struct.pack_into('<H',context,0x1a,1)
        a.u.mem_write(0x3002000,bytes(context))
        a.u.mem_write(0x3003000,b'\xff')
        assert a.call(0x10f4fe0,0x3002000)==0
        assert a.u.mem_read(0x3003000,1)==bytes([value])
        assert a.u.mem_read(config_address,1)==bytes([value])
        predicate=a.call(0x105e0e8)
        assert predicate==int(0xc2<=value<=0xfe)
        read_cases.append({'value':value,'mode_predicate':predicate})
    status_cases=[]
    for state in (1,2,3):
        status[0]=state
        a.u.mem_write(0x3003000,b'\xa5')
        result=a.call(0x10f4fe0,0x3002000)
        assert result==(10 if state==2 else 1)
        assert a.u.mem_read(0x3003000,1)==b'\xa5'
        status_cases.append({'storage_status':state,'return':result})
    assert not storage_writes
    return {'passed':True,'hashes':HASHES,'fe23_storage_region_writes':storage_writes,'builtin_images':images,'builtin_lookup_cases':135,
            'unknown_or_null_lookup_cases':4,'debug_parser_cases':rows,'aux_mode_builder_cases':mode_rows,
            'fe23_read_and_predicate_cases':read_cases,'fe23_storage_status_cases':status_cases,
            'intercepts':['aux 103f684 storage status','main 153fa4 ACK','main 154022 NRC','main 13d39c command consumer','aux 105fb66 IPC transport'],
            'limits':'Exact recovered 008 images, synthetic state. No filesystem loader demonstrated by imgviewHUD. FE23 read dispatcher uses native initialized routing and getter; storage completion is substituted. No outer diagnostic admission, external mode activation, upload, GPU rendering, warning arbitration, vehicle I/O or installed-byte equivalence established.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in HASHES:p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    blobs={k:getattr(args,k).read_bytes() for k in HASHES}
    for key,blob in blobs.items():
        if hashlib.sha256(blob).hexdigest()!=HASHES[key]:raise SystemExit('Wrong exact-008 '+key+' image')
    report=verify(blobs)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: 135 built-in lookups, 4 missing/null, 14 parser cases, 6 auxiliary payload cases, 256 FE23 reads/predicates, 3 storage-status cases; offline only')

if __name__=='__main__':main()
