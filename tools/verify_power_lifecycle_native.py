#!/usr/bin/env python3
"""Pinned native lifecycle decisions. No OS, service, power control or car I/O.

Executes generated payload decoding, proxy caching, original client forwarding,
original HUMode consumer, and subscription construction to framework boundaries.
Base event/header, connection and observer storage are disclosed fixtures. A raw
DSI client is NOT thereby established compatible with MoCCA's event envelope.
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
O, E, S, B, V, P, END = (0x10000000, 0x10001000, 0x10002000, 0x10003000, 0x10004000, 0x10005000, 0x1000f000)
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)

class Lab:
    def __init__(self, path, pin=PIN):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
        self.u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        with path.open('rb') as f:
            elf = ELFFile(f)
            segs = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
            lo = min(s['p_vaddr'] for s in segs) & ~4095
            hi = (max(s['p_vaddr']+s['p_memsz'] for s in segs)+4095)&~4095
            self.u.mem_map(lo, hi-lo)
            for s in segs: self.u.mem_write(s['p_vaddr'], s.data())
            p = elf.get_section_by_name('.plt')
            self.plt = (p['sh_addr'], p['sh_addr']+p['sh_size'])
        self.u.mem_map(O, 0x20000)
        self.u.hook_add(UC_HOOK_CODE, self.hook)
        self.reset()

    def w(self, p, x): self.u.mem_write(p, struct.pack('<I', x & 0xffffffff))
    def r(self, p): return struct.unpack('<I', self.u.mem_read(p, 4))[0]
    def text(self, p): return bytes(self.u.mem_read(p, 160)).split(b'\0')[0].decode('ascii')
    def reset(self):
        self.u.mem_write(O, bytes(0x10000)); self.events = []
        self.registered=False
        self.w(O, V); self.w(V+0x24, END+4)
    def ret(self, value=0):
        self.u.reg_write(UC_ARM_REG_R0, value)
        self.u.reg_write(UC_ARM_REG_PC, self.u.reg_read(UC_ARM_REG_LR))
    def hook(self, u, pc, size, unused):
        a = [u.reg_read(r) for r in REGS]
        if pc == END: u.emu_stop()
        elif pc == END+4:
            self.events.append({'profile_active': a[1]}); self.ret()
        elif pc == END+8: raise ValueError('native stream requests missing bytes')
        elif pc == END+12:
            self.events.append({'stub_reply':self.r(a[1]+0x24),'attribute':self.r(a[1]+0x28),'value':self.r(a[1]+0x50)});self.ret()
        elif pc == 0x11b684:
            self.u.mem_write(a[0],bytes(self.u.mem_read(a[1],8)));self.ret(a[0])
        elif pc == 0x11b45c:self.ret(int(self.registered))
        elif pc == 0x128684:self.ret(0) # modeled listener lookup/storage
        elif pc == 0x12914c:
            self.events.append({'listener_added':self.r(a[1])});self.ret(0)
        elif pc == 0x11bca8:
            assert a[0]==0x58;self.ret(E+0x100)
        elif pc == 0x11ba74:
            self.w(a[0]+0x24,a[2]);self.w(a[0]+0x28,a[3]);self.ret(a[0])
        elif pc == 0x11b444:
            self.events.append({'listener_removed':self.r(a[1]+0x34)});self.ret()
        elif pc in (0x11bc90, 0x11c14c, 0x11b9a8):
            self.events.append({'trace': self.text(a[1])}); self.ret()
        elif pc == 0x11bf0c:
            self.events.append({'set_state': a[1], 'validity': a[2]}); self.ret()
        elif pc == 0x11b648:
            self.events.append({'notify': a[1], 'result': a[3]}); self.ret()
        elif pc == 0x1efc54:
            self.events.append({'republish': a[1], 'value': self.r(a[0]+0x54)})
            self.w(a[0]+0x88, 2); self.ret()
        elif pc == 0x11c074: self.ret(0x231000)
        elif pc == 0x11b990: self.ret()
        elif pc == 0x1f0228: self.ret(a[0])  # disclosed class-cast fixture only
        elif pc == 0x11b360: raise ValueError('native address/class assertion')
        elif pc in (0x11afac, 0x11ae14):
            self.events.append({'subscription': 'set' if pc == 0x11afac else 'clear', 'attribute': a[1]}); self.ret()
        elif self.plt[0] <= pc < self.plt[1]: raise ValueError('unmodeled external '+hex(pc))
    def call(self, pc, *args):
        for r,a in zip(REGS,args): self.u.reg_write(r,a)
        self.u.reg_write(UC_ARM_REG_SP, O+0x1f000)
        self.u.reg_write(UC_ARM_REG_LR, END)
        self.u.emu_start(pc, END, count=15000)
        assert self.u.reg_read(UC_ARM_REG_PC)==END, 'instruction budget'
        return self.u.reg_read(UC_ARM_REG_R0)
    def decode(self, value, length=4):
        self.w(E, 0xc0000000); self.w(S, V)
        self.w(V+0x10, END+8); self.w(V+0x14, END+8); self.w(V+0x18, END+8)
        self.w(S+0x30, B); self.w(S+0x38, length); self.w(S+0x3c, B); self.w(B,value)
        self.call(0x125bb0, S, E)
        return self.r(E+0x10)

def run(path):
    n=Lab(path); cases=[]; names=[]
    for mode in range(39):
        names.append(n.text(n.call(0x1ec4d0, mode)))
        n.reset(); assert n.decode(mode)==mode
        # Base event header fixture. Execute native proxy cache/validity logic.
        n.w(E+0x24,0x202); n.w(E+0x28,0xc0000000); n.w(E+0x50,mode)
        n.call(0x1f023c,O,E); assert n.r(O+0x6c)==mode
        assert n.events[-2:]==[{'set_state':0xc0000000,'validity':2},{'notify':0xc0000000,'result':0x202}]
        # Original ProfileManager observer, at its true complete function entry.
        n.w(P+0x15c,O); n.w(P+0x80,V); n.w(V+0x24,END+4)
        n.w(E+0x1c,0x202); n.w(E+0x20,0xc0000000)
        n.call(0x1d87b4,P,E)
        active=[e['profile_active'] for e in n.events if 'profile_active' in e]
        assert active==[int(mode in (2,3,36,37))], (mode,active)
        cases.append({'case':'mode_decode_proxy_consumer','mode':mode,'name':names[-1],'factory_profile_active':bool(active[0])})
    for length in range(4):
        n.reset()
        try: n.decode(2,length)
        except ValueError as ex: assert str(ex)=='native stream requests missing bytes'
        else: raise AssertionError('truncated stream accepted')
        cases.append({'case':'truncated_payload','bytes':length,'boundary':'native stream refill/read; modeled unavailable'})
    for wrong in (None,'component','instance'):
        n.reset();n.w(O+0x14,4);n.w(O+0x18,3);n.w(E+0x18,5 if wrong=='component' else 4);n.w(E+0x1c,5 if wrong=='instance' else 3)
        n.w(E+0x24,0x202);n.w(E+0x28,0xc0000000);n.w(E+0x50,6)
        try:n.call(0x1f0448,O,E)
        except ValueError as ex:assert wrong and str(ex)=='native address/class assertion'
        else:assert wrong is None and n.r(O+0x6c)==6
        cases.append({'case':'native_proxy_address_guard','mismatch':wrong,'class_cast_modeled':True})
    for result,attr in ((0x203,0xc0000000),(0x205,0xc0000000),(0x202,0xc0000001)):
        n.reset(); n.w(P+0x15c,O); n.w(P+0x80,V); n.w(V+0x24,END+4)
        n.w(E+0x1c,result);n.w(E+0x20,attr)
        n.call(0x1d87b4,P,E)
        assert not any('profile_active' in e for e in n.events)
        cases.append({'case':'consumer_rejection','result':result,'attribute':attr,'events':n.events})
    n.reset(); n.w(P+0x15c,O);n.w(P+0x150,B)
    n.call(0x1d8984,P,O)
    assert {'subscription':'set','attribute':0xc0000000} in n.events
    cases.append({'case':'actual_profile_connect','events':n.events})
    for enable in (0,1):
        n.reset();n.w(P+0x1c,O);n.call(0x1ef664,P,0xc0000000,enable)
        assert n.events==[{'subscription':'set' if enable else 'clear','attribute':0xc0000000}]
        cases.append({'case':'generated_client_subscription','enabled':enable,'events':n.events})
    # Original bridge callback checks DataState==2; publisher suppresses equal valid values.
    n.reset();n.w(E,2);n.w(B,2)
    n.call(0x13e208,P,E,B);n.call(0x13e208,P,E,B)
    n.w(E,6);n.call(0x13e208,P,E,B)
    n.w(B,1);n.w(E,2);n.call(0x13e208,P,E,B)
    assert n.events==[{'republish':0xc0000000,'value':2},{'republish':0xc0000000,'value':6}]
    cases.append({'case':'native_bridge_duplicate_and_invalid','events':n.events})
    for registered,request in ((False,0x101),(True,0x101),(True,0x102),(True,0x100)):
        n.reset();n.registered=registered;n.w(V+0xc,END+12);n.w(O+0x88,2);n.w(O+0x54,2)
        n.w(E+0x30,request);n.w(E+0x34,0xc0000000)
        n.call(0x1effd4,O,E)
        expected=([{'listener_added':0xc0000000},{'stub_reply':0x202,'attribute':0xc0000000,'value':2}] if registered and request==0x101 else [{'listener_removed':0xc0000000}] if request==0x102 else [])
        assert n.events==expected,n.events
        cases.append({'case':'native_stub_request','registration_fixture':registered,'request':request,'events':n.events})
    return {'schema':1,'native_input_sha256':PIN,'cases':cases,'passed':True,'humode_names':names,
      'scope':'native decision code; base headers, observer storage, connection and framework boundaries modeled',
      'live_service':False,'wire_adapter_qualified':False,'battery_causality':False,
      'important_limit':'Profile-active is not ignition-on. HUMode change-only notifications are not periodic freshness witnesses. This harness does not execute the CDSI transport; see the separate native DSI boundary test. Servicebroker attachment and actual shutdown transitions remain unproved.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=run(a.input)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({'passed':True,'cases':len(result['cases']),'wire_adapter_qualified':False}))
